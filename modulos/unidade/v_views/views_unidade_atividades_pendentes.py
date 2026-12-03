import datetime
from io import BytesIO

from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Prefetch, Q
from django.http import JsonResponse, HttpResponse
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, Cm
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

from modulos.unidade.decorators import (
    admin_unidade_atividades_pendentes,
    admin_unidade_atividades_pendentes_administracao,
)
from modulos.unidade.models import (
    AtividadesPendentes,
    AtividadesPendentesAtualizacoes,
    PessoaVinculada,
    ReuniaoComandoGrupos,
)


# =========================================================
# Helpers
# =========================================================
def _set_cell_background(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn('w:shd'))
    if shd is None:
        shd = OxmlElement('w:shd')
        tc_pr.append(shd)
    shd.set(qn('w:fill'), fill)


def _set_cell_width(cell, width_cm):
    cell.width = Cm(width_cm)


def _set_table_width(table, total_width_cm):
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    tbl_w = tbl_pr.find(qn('w:tblW'))
    if tbl_w is None:
        tbl_w = OxmlElement('w:tblW')
        tbl_pr.append(tbl_w)
    tbl_w.set(qn('w:type'), 'dxa')
    tbl_w.set(qn('w:w'), str(int(total_width_cm * 567)))


def _set_table_fixed_layout(table):
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    tbl_layout = tbl_pr.find(qn('w:tblLayout'))
    if tbl_layout is None:
        tbl_layout = OxmlElement('w:tblLayout')
        tbl_pr.append(tbl_layout)
    tbl_layout.set(qn('w:type'), 'fixed')


def _set_cell_margins(cell, top=60, start=70, bottom=60, end=70):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.find(qn('w:tcMar'))
    if tc_mar is None:
        tc_mar = OxmlElement('w:tcMar')
        tc_pr.append(tc_mar)

    for margem, valor in {
        'top': top,
        'start': start,
        'bottom': bottom,
        'end': end,
    }.items():
        node = tc_mar.find(qn(f'w:{margem}'))
        if node is None:
            node = OxmlElement(f'w:{margem}')
            tc_mar.append(node)
        node.set(qn('w:w'), str(valor))
        node.set(qn('w:type'), 'dxa')


def _set_table_borders(table, outer_size=12, inner_size=6, color="000000"):
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    tbl_borders = tbl_pr.find(qn('w:tblBorders'))

    if tbl_borders is None:
        tbl_borders = OxmlElement('w:tblBorders')
        tbl_pr.append(tbl_borders)

    specs = {
        'top': outer_size,
        'left': outer_size,
        'bottom': outer_size,
        'right': outer_size,
        'insideH': inner_size,
        'insideV': inner_size,
    }

    for border_name, size in specs.items():
        border = tbl_borders.find(qn(f'w:{border_name}'))
        if border is None:
            border = OxmlElement(f'w:{border_name}')
            tbl_borders.append(border)

        border.set(qn('w:val'), 'single')
        border.set(qn('w:sz'), str(size))
        border.set(qn('w:space'), '0')
        border.set(qn('w:color'), color)


def _set_paragraph_spacing(paragraph, before=0, after=0, line=1.0):
    paragraph.paragraph_format.space_before = Pt(before)
    paragraph.paragraph_format.space_after = Pt(after)
    paragraph.paragraph_format.line_spacing = line


def _write_label_value_in_cell(cell, label, value, bg=None, font_size=10):
    cell.text = ""
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    _set_cell_margins(cell)

    if bg:
        _set_cell_background(cell, bg)

    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    _set_paragraph_spacing(p, before=0, after=0, line=1.0)

    r1 = p.add_run(f"{label}: ")
    _set_run_font(r1, size=font_size, bold=True)

    r2 = p.add_run(str(value) if value not in [None, ""] else "N/D")
    _set_run_font(r2, size=font_size, bold=False)


def _get_pessoa_vinculada_from_user(user):
    try:
        return PessoaVinculada.objects.get(user=user)
    except PessoaVinculada.DoesNotExist:
        return None


def _user_pode_gerir_atualizacoes(user, atividade):
    """
    Pode gerir atualizações se:
    - for a pessoa responsável da atividade
    - OU pertencer a um dos grupos atribuídos à atividade
    """
    pessoa = _get_pessoa_vinculada_from_user(user)

    if not pessoa or not atividade:
        return False

    if atividade.pessoa_atribuicao_id == pessoa.id:
        return True

    return atividade.grupo_atribuicao.filter(
        pessoas_grupo__pessoas=pessoa
    ).exists()


def _formatar_numero_atividade(atividade):
    if not atividade.numero or not atividade.data:
        return ""
    return f"{atividade.numero:02d}/{str(atividade.data.year)[-2:]}"


def _proximo_numero_atividade():
    ultima = AtividadesPendentes.objects.order_by('-numero').first()
    return (ultima.numero + 1) if ultima and ultima.numero else 1


def _get_atividades_qs(mostrar, ano_selecionado=None):
    qs = AtividadesPendentes.objects.select_related(
        "pessoa_atribuicao",
        "pessoa_atribuicao__user"
    ).prefetch_related(
        "grupo_atribuicao",
        Prefetch(
            "atualizacoes",
            queryset=AtividadesPendentesAtualizacoes.objects.select_related(
                "efetuado_por_user",
                "efetuado_por_user__pessoa_vinculada"
            ).order_by("-data", "-id")
        )
    ).order_by("-data", "-numero", "-id")

    if mostrar == "global_abertas":
        return qs.filter(concluido=False)

    if ano_selecionado is not None:
        qs = qs.filter(data__year=ano_selecionado)

    if mostrar != "todas":
        qs = qs.filter(concluido=False)

    return qs


def _set_run_font(run, size=10, bold=False):
    run.bold = bold
    run.font.name = "Arial"
    run.font.size = Pt(size)


def _get_nome_prioridade(prioridade):
    mapa = {
        1: "1",
        2: "2",
        3: "3",
    }
    return mapa.get(prioridade, "3")


def _get_cor_prioridade_hex(prioridade):
    mapa = {
        1: "ED5565",
        2: "F8AC59",
        3: "1AB394",
    }
    return mapa.get(prioridade, "1AB394")


def _get_cor_prioridade_css(prioridade):
    mapa = {
        1: "#ed5565",
        2: "#f8ac59",
        3: "#1ab394",
    }
    return mapa.get(prioridade, "#1ab394")


def _get_nome_pessoa_atualizacao(atualizacao):
    if not atualizacao or not atualizacao.efetuado_por_user:
        return ""

    user = atualizacao.efetuado_por_user

    pessoa = getattr(user, "pessoa_vinculada", None)
    if pessoa and getattr(pessoa, "posto_forma_arma_primeiro_e_ultimo_nome", None):
        return pessoa.posto_forma_arma_primeiro_e_ultimo_nome

    pessoa = PessoaVinculada.objects.filter(user=user).first()
    if pessoa and pessoa.posto_forma_arma_primeiro_e_ultimo_nome:
        return pessoa.posto_forma_arma_primeiro_e_ultimo_nome

    return user.get_username() or ""


def _add_atividade_relatorio(doc, atividade, is_last=False):
    numero_formatado = _formatar_numero_atividade(atividade)

    grupos_txt = "; ".join(
        [g.abreviatura for g in atividade.grupo_atribuicao.all()]
    ) or "N/D"

    responsavel = ""
    if atividade.pessoa_atribuicao:
        responsavel = (
                getattr(
                    atividade.pessoa_atribuicao,
                    "posto_forma_arma_primeiro_e_ultimo_nome",
                    None
                )
                or getattr(
            atividade.pessoa_atribuicao,
            "nim_posto_forma_arma_nome_completo",
            None
        )
                or str(atividade.pessoa_atribuicao)
        )

    data_txt = atividade.data.strftime("%d/%m/%Y") if atividade.data else "N/D"
    data_limite_txt = atividade.data_limite.strftime("%d/%m/%Y") if atividade.data_limite else "N/D"
    designacao_txt = atividade.designacao or "N/D"
    intencao_txt = atividade.intensao_do_cmdt or "N/D"
    prioridade_txt = _get_nome_prioridade(atividade.prioridade)
    prioridade_cor = _get_cor_prioridade_hex(atividade.prioridade)

    tabela = doc.add_table(rows=5, cols=5)
    tabela.style = "Table Grid"
    tabela.alignment = WD_TABLE_ALIGNMENT.CENTER
    tabela.autofit = False

    _set_table_fixed_layout(tabela)
    _set_table_width(tabela, 17.2)
    _set_table_borders(tabela, outer_size=12, inner_size=6, color="000000")

    larguras = [2.60, 3.15, 2.20, 2.10, 3.15]

    for row in tabela.rows:
        for idx, largura in enumerate(larguras):
            _set_cell_width(row.cells[idx], largura)
            row.cells[idx].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            _set_cell_margins(row.cells[idx])

    # Linha 1
    _write_label_value_in_cell(
        tabela.cell(0, 0),
        "Atividade",
        numero_formatado,
        bg="D9D9D9",
        font_size=10
    )
    _write_label_value_in_cell(tabela.cell(0, 1), "Origem", atividade.origem or "N/D", font_size=10)
    _write_label_value_in_cell(tabela.cell(0, 2), "Data", data_txt, font_size=10)

    cell_prioridade = tabela.cell(0, 3)
    _write_label_value_in_cell(cell_prioridade, "Prioridade", prioridade_txt, bg=prioridade_cor, font_size=10)

    cell_prioridade_p = cell_prioridade.paragraphs[0]
    for run in cell_prioridade_p.runs:
        run.font.color.rgb = None

    _write_label_value_in_cell(tabela.cell(0, 4), "Data-Limite", data_limite_txt, font_size=10)

    # Linha 2 - Designação
    cell_designacao = tabela.cell(1, 0).merge(tabela.cell(1, 4))
    _write_label_value_in_cell(cell_designacao, "Designação", designacao_txt, font_size=10)

    # Linha 3 - Intenção do Comandante
    cell_intencao = tabela.cell(2, 0).merge(tabela.cell(2, 4))
    _write_label_value_in_cell(cell_intencao, "Intenção do Comandante", intencao_txt, font_size=10)

    # Linha 4 - Grupo(s) + Responsável
    _write_label_value_in_cell(tabela.cell(3, 0), "Grupo(s)", grupos_txt, font_size=10)
    cell_responsavel = tabela.cell(3, 1).merge(tabela.cell(3, 4))
    _write_label_value_in_cell(cell_responsavel, "Responsável", responsavel or "N/D", font_size=10)

    # Linha 5 - Atualizações
    cell_atualizacoes = tabela.cell(4, 0).merge(tabela.cell(4, 4))
    cell_atualizacoes.text = ""
    cell_atualizacoes.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    _set_cell_margins(cell_atualizacoes)

    p = cell_atualizacoes.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    _set_paragraph_spacing(p, before=0, after=0, line=1.0)

    r = p.add_run("Atualizações:")
    _set_run_font(r, size=10, bold=True)

    atualizacoes = list(atividade.atualizacoes.all())

    if atualizacoes:
        for atualizacao in atualizacoes:
            texto_data = atualizacao.data.strftime("%d/%m/%Y") if atualizacao.data else "N/D"
            nome_pessoa = _get_nome_pessoa_atualizacao(atualizacao)

            texto_linha = f"{texto_data} – {atualizacao.atualizacao}"
            if nome_pessoa:
                texto_linha += f" ({nome_pessoa})"

            p = cell_atualizacoes.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            _set_paragraph_spacing(p, before=0, after=0, line=1.0)

            r = p.add_run(texto_linha)
            _set_run_font(r, size=10, bold=False)
    else:
        p = cell_atualizacoes.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        _set_paragraph_spacing(p, before=0, after=0, line=1.0)

        r = p.add_run("Sem atualizações")
        _set_run_font(r, size=10, bold=False)

    if not is_last:
        doc.add_paragraph("")


# =========================================================
# Página principal
# =========================================================

@login_required(login_url="/login/")
def unidade_atividades_pendentes(request):
    ano_atual = datetime.date.today().year

    mostrar = request.GET.get("mostrar", "abertas")
    ano_param = request.GET.get("ano")

    try:
        ano_selecionado = int(ano_param) if ano_param else ano_atual
    except (TypeError, ValueError):
        ano_selecionado = ano_atual

    ano_min = 2020
    ano_max = ano_atual + 10

    if ano_selecionado < ano_min:
        ano_selecionado = ano_min
    elif ano_selecionado > ano_max:
        ano_selecionado = ano_max

    anos_filtro = list(range(ano_min, ano_max + 1))

    atividades = list(_get_atividades_qs(mostrar, ano_selecionado))

    pessoa_user = _get_pessoa_vinculada_from_user(request.user)
    admin_atividades = admin_unidade_atividades_pendentes_administracao(request.user)

    permissoes_atualizacoes = {}
    numeros_formatados = {}

    for atividade in atividades:
        permissoes_atualizacoes[atividade.id] = _user_pode_gerir_atualizacoes(
            request.user,
            atividade
        )
        numeros_formatados[atividade.id] = _formatar_numero_atividade(atividade)

    context = {
        "atividades": atividades,
        "hoje": timezone.localdate(),
        "mostrar": mostrar,
        "admin_atividades": admin_atividades,
        "pessoa_user": pessoa_user,
        "permissoes_atualizacoes": permissoes_atualizacoes,
        "numeros_formatados": numeros_formatados,
        "ano_selecionado": ano_selecionado,
        "anos_filtro": anos_filtro,
        "ano_atual": ano_atual,
    }

    return render(
        request,
        'unidade/atividades_pendentes/atividades_pendentes.html',
        context
    )


# =========================================================
# Exportação Word
# =========================================================

@login_required(login_url="/login/")
def unidade_atividades_pendentes_relatorio_word(request):
    if request.method != "POST":
        return HttpResponse("Método inválido.", status=405)

    ids = request.POST.getlist("atividades_ids")

    ids_validos = []
    for valor in ids:
        try:
            ids_validos.append(int(valor))
        except (TypeError, ValueError):
            continue

    if not ids_validos:
        return HttpResponse("Não selecionou atividades.", status=400)

    atividades = list(
        AtividadesPendentes.objects.filter(id__in=ids_validos)
        .select_related(
            "pessoa_atribuicao",
            "pessoa_atribuicao__user"
        )
        .prefetch_related(
            "grupo_atribuicao",
            Prefetch(
                "atualizacoes",
                queryset=AtividadesPendentesAtualizacoes.objects.select_related(
                    "efetuado_por_user",
                    "efetuado_por_user__pessoa_vinculada"
                ).order_by("data", "id")
            )
        )
        .order_by("-data", "-numero", "-id")
    )

    if not atividades:
        return HttpResponse("Não existem atividades válidas para exportar.", status=404)

    doc = Document()

    sec = doc.sections[0]
    sec.top_margin = Pt(50)
    sec.bottom_margin = Pt(45)
    sec.left_margin = Pt(50)
    sec.right_margin = Pt(50)

    style = doc.styles["Normal"]
    style.font.name = "Arial"
    style.font.size = Pt(10)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run("Regimento de Transmissões")
    _set_run_font(r, size=12, bold=True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run(
        f"Relatório das Atividades Pendentes em {timezone.localdate().strftime('%d/%m/%Y')}"
    )
    _set_run_font(r, size=11, bold=False)

    doc.add_paragraph("")

    total = len(atividades)
    for idx, atividade in enumerate(atividades, start=1):
        _add_atividade_relatorio(
            doc,
            atividade,
            is_last=(idx == total)
        )

    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)

    response = HttpResponse(
        buffer.getvalue(),
        content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
    response["Content-Disposition"] = (
        f'attachment; filename="relatorio_atividades_pendentes_{timezone.localdate().strftime("%Y%m%d")}.docx"'
    )
    return response


# =========================================================
# Modais Atividade
# =========================================================

@login_required(login_url="/login/")
@user_passes_test(admin_unidade_atividades_pendentes_administracao, login_url='/acesso_negado/')
def unidade_atividade_pendente_modal(request, atividade_id=None):
    atividade = None

    if atividade_id:
        atividade = get_object_or_404(AtividadesPendentes, id=atividade_id)

    grupos = ReuniaoComandoGrupos.objects.all().order_by("ordem")

    pessoas = PessoaVinculada.objects.filter(
        Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Colaborador"
        ) |
        Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
            user__pessoa_vinculada_identificacao__em_formacao=False,
            user__pessoa_vinculada_colocacao__subunidade__isnull=False,
        ),
        conta_administrativa=False,
    ).distinct().order_by(
        "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa"
    )

    grupos_ids = []
    if atividade:
        grupos_ids = list(atividade.grupo_atribuicao.values_list("id", flat=True))

    context = {
        "atividade": atividade,
        "grupos": grupos,
        "pessoas": pessoas,
        "grupos_ids": grupos_ids,
        "proximo_numero": _proximo_numero_atividade(),
        "hoje": datetime.date.today(),
        "prioridades": [1, 2, 3],
    }

    return render(
        request,
        "unidade/atividades_pendentes/modals/modal_atividade_form.html",
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_atividades_pendentes_administracao, login_url='/acesso_negado/')
def unidade_atividade_pendente_guardar(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "erro": "Método inválido."}, status=400)

    atividade_id = request.POST.get("atividade_id")

    if atividade_id:
        atividade = get_object_or_404(AtividadesPendentes, id=atividade_id)
    else:
        atividade = AtividadesPendentes()

    numero = request.POST.get("numero")
    origem = request.POST.get("origem")
    data = request.POST.get("data")
    data_limite = request.POST.get("data_limite") or None
    designacao = request.POST.get("designacao")
    prioridade = request.POST.get("prioridade") or "3"
    intensao_do_cmdt = request.POST.get("intensao_do_cmdt") or None
    pessoa_atribuicao_id = request.POST.get("pessoa_atribuicao") or None
    concluido = request.POST.get("concluido") == "true"
    data_fechado = request.POST.get("data_fechado") or None
    observacoes = request.POST.get("observacoes")
    grupos_ids = request.POST.getlist("grupo_atribuicao")

    if not numero or not origem or not data or not designacao or not pessoa_atribuicao_id:
        return JsonResponse({"success": False, "erro": "Preencha os campos obrigatórios."}, status=400)

    if not grupos_ids:
        return JsonResponse({"success": False, "erro": "Tem de selecionar pelo menos um grupo de atribuição."}, status=400)

    try:
        prioridade = int(prioridade)
    except (TypeError, ValueError):
        return JsonResponse({"success": False, "erro": "Prioridade inválida."}, status=400)

    if prioridade not in [1, 2, 3]:
        return JsonResponse({"success": False, "erro": "A prioridade tem de ser 1, 2 ou 3."}, status=400)

    atividade.numero = numero
    atividade.origem = origem
    atividade.data = data
    atividade.data_limite = data_limite
    atividade.designacao = designacao
    atividade.prioridade = prioridade
    atividade.intensao_do_cmdt = intensao_do_cmdt
    atividade.pessoa_atribuicao_id = pessoa_atribuicao_id
    atividade.concluido = concluido
    atividade.data_fechado = data_fechado
    atividade.observacoes = observacoes
    atividade.save()

    atividade.grupo_atribuicao.set(grupos_ids)

    return JsonResponse({"success": True})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_atividades_pendentes_administracao, login_url='/acesso_negado/')
def unidade_atividade_pendente_apagar_modal(request, atividade_id):
    atividade = get_object_or_404(AtividadesPendentes, id=atividade_id)

    context = {
        "atividade": atividade
    }

    return render(
        request,
        "unidade/atividades_pendentes/modals/modal_atividade_delete.html",
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_atividades_pendentes_administracao, login_url='/acesso_negado/')
def unidade_atividade_pendente_apagar(request, atividade_id):
    if request.method != "POST":
        return JsonResponse({"success": False, "erro": "Método inválido."}, status=400)

    atividade = get_object_or_404(AtividadesPendentes, id=atividade_id)
    atividade.delete()

    return JsonResponse({"success": True})


# =========================================================
# Modais Atualizações
# =========================================================

@login_required(login_url="/login/")
def unidade_atividade_pendente_atualizacao_modal(request, atividade_id, atualizacao_id=None):
    atividade = get_object_or_404(AtividadesPendentes, id=atividade_id)

    if not _user_pode_gerir_atualizacoes(request.user, atividade):
        return JsonResponse({"success": False, "erro": "Sem permissão."}, status=403)

    atualizacao = None
    if atualizacao_id:
        atualizacao = get_object_or_404(
            AtividadesPendentesAtualizacoes,
            id=atualizacao_id,
            atividade_pendente=atividade
        )

    context = {
        "atividade": atividade,
        "atualizacao": atualizacao,
        "hoje": datetime.date.today(),
    }

    return render(
        request,
        "unidade/atividades_pendentes/modals/modal_atualizacao_form.html",
        context
    )


@login_required(login_url="/login/")
def unidade_atividade_pendente_atualizacao_guardar(request, atividade_id):
    if request.method != "POST":
        return JsonResponse({"success": False, "erro": "Método inválido."}, status=400)

    atividade = get_object_or_404(AtividadesPendentes, id=atividade_id)

    if not _user_pode_gerir_atualizacoes(request.user, atividade):
        return JsonResponse({"success": False, "erro": "Sem permissão."}, status=403)

    atualizacao_id = request.POST.get("atualizacao_id")

    if atualizacao_id:
        atualizacao = get_object_or_404(
            AtividadesPendentesAtualizacoes,
            id=atualizacao_id,
            atividade_pendente=atividade
        )
    else:
        atualizacao = AtividadesPendentesAtualizacoes(
            atividade_pendente=atividade
        )

    data = request.POST.get("data")
    texto = request.POST.get("atualizacao")

    if not data or not texto:
        return JsonResponse({"success": False, "erro": "Preencha os campos obrigatórios."}, status=400)

    atualizacao.data = data
    atualizacao.atualizacao = texto
    atualizacao.efetuado_por_user = request.user
    atualizacao.save()

    return JsonResponse({"success": True})


@login_required(login_url="/login/")
def unidade_atividade_pendente_atualizacao_apagar_modal(request, atividade_id, atualizacao_id):
    atividade = get_object_or_404(AtividadesPendentes, id=atividade_id)

    if not _user_pode_gerir_atualizacoes(request.user, atividade):
        return JsonResponse({"success": False, "erro": "Sem permissão."}, status=403)

    atualizacao = get_object_or_404(
        AtividadesPendentesAtualizacoes,
        id=atualizacao_id,
        atividade_pendente=atividade
    )

    context = {
        "atividade": atividade,
        "atualizacao": atualizacao,
    }

    return render(
        request,
        "unidade/atividades_pendentes/modals/modal_atualizacao_delete.html",
        context
    )


@login_required(login_url="/login/")
def unidade_atividade_pendente_atualizacao_apagar(request, atividade_id, atualizacao_id):
    if request.method != "POST":
        return JsonResponse({"success": False, "erro": "Método inválido."}, status=400)

    atividade = get_object_or_404(AtividadesPendentes, id=atividade_id)

    if not _user_pode_gerir_atualizacoes(request.user, atividade):
        return JsonResponse({"success": False, "erro": "Sem permissão."}, status=403)

    atualizacao = get_object_or_404(
        AtividadesPendentesAtualizacoes,
        id=atualizacao_id,
        atividade_pendente=atividade
    )

    atualizacao.delete()

    return JsonResponse({"success": True})
