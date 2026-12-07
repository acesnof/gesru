from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.utils import timezone
from io import BytesIO
from datetime import datetime
from django.http import HttpResponse
from django.db.models import Case, When, IntegerField
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, Cm
from docx.enum.section import WD_ORIENT

from modulos.unidade.decorators import (
    admin_unidade_gestao_eventos_tarefas,
    admin_unidade_gestao_eventos_tarefas_administracao,
)
from modulos.unidade.models import (
    GestaoEventosTarefas,
    GestaoEventosTarefasGrupos,
    GestaoEventosTarefasGruposPessoas,
    PessoaVinculada,
)
from modulos.anos import anos_aplicacao


# =========================================================
# Helpers
# =========================================================
def _parse_datetime_local(valor):
    """
    Converte valores vindos de <input type="datetime-local"> para datetime.
    Recebe algo como: '2026-04-16T14:30'
    """
    valor = (valor or "").strip()
    if not valor:
        return None

    try:
        return datetime.fromisoformat(valor)
    except ValueError:
        raise ValueError("Formato de data/hora inválido.")


def _parse_eventos_ids_post(request):
    eventos_ids = request.POST.getlist("eventos_ids")

    if not eventos_ids:
        eventos_ids_txt = (request.POST.get("eventos_ids_txt") or "").strip()
        if eventos_ids_txt:
            eventos_ids = [x.strip() for x in eventos_ids_txt.split(",") if x.strip()]

    ids_validos = []
    for x in eventos_ids:
        try:
            ids_validos.append(int(x))
        except (TypeError, ValueError):
            continue

    return ids_validos


def _ordenar_queryset_por_ids(queryset, ids_ordenados):
    whens = [When(id=pk, then=pos) for pos, pk in enumerate(ids_ordenados)]
    if not whens:
        return queryset.none()

    return queryset.annotate(
        _ordem_exportacao=Case(
            *whens,
            output_field=IntegerField()
        )
    ).order_by("_ordem_exportacao")


def _obter_eventos_exportacao(request, ids_ordenados):
    queryset = GestaoEventosTarefas.objects.select_related("grupo")

    queryset = _ordenar_queryset_por_ids(queryset.filter(id__in=ids_ordenados), ids_ordenados)

    eventos = list(queryset)

    eventos_info = []
    for evento in eventos:
        eventos_info.append({
            "obj": evento,
            "numero_formatado": _formatar_numero_evento_tarefa(evento),
            "efetivo_texto": (
                f"{evento.efetivo_oficiais}/"
                f"{evento.efetivo_sargentos}/"
                f"{evento.efetivo_pracas}"
                f"{f'/{evento.efetivo_civis}' if evento.efetivo_civis else ''}"
            ),
        })

    return eventos_info


def _set_run_font(run, size=11, bold=False):
    run.font.name = "Arial"
    run.font.size = Pt(size)
    run.bold = bold


def _set_cell_text(cell, text, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT, font_size=10):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    run = p.add_run(str(text) if text is not None else "")
    run.bold = bold
    run.font.name = "Arial"
    run.font.size = Pt(font_size)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def _set_cell_background(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), fill)
    tc_pr.append(shd)


def _set_table_fixed_layout(table):
    tbl = table._tbl
    tblPr = tbl.tblPr

    tblLayout = tblPr.find(qn("w:tblLayout"))
    if tblLayout is None:
        tblLayout = OxmlElement("w:tblLayout")
        tblPr.append(tblLayout)

    tblLayout.set(qn("w:type"), "fixed")


def _set_cell_width(cell, width_cm):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()

    tcW = tcPr.find(qn("w:tcW"))
    if tcW is None:
        tcW = OxmlElement("w:tcW")
        tcPr.append(tcW)

    width_twips = int(width_cm * 567)
    tcW.set(qn("w:w"), str(width_twips))
    tcW.set(qn("w:type"), "dxa")


def _set_table_width(table, width_cm):
    tbl = table._tbl
    tblPr = tbl.tblPr

    tblW = tblPr.find(qn("w:tblW"))
    if tblW is None:
        tblW = OxmlElement("w:tblW")
        tblPr.append(tblW)

    width_twips = int(width_cm * 567)
    tblW.set(qn("w:w"), str(width_twips))
    tblW.set(qn("w:type"), "dxa")


def _set_row_cant_split(row):
    tr = row._tr
    tr_pr = tr.get_or_add_trPr()

    cant_split = tr_pr.find(qn('w:cantSplit'))
    if cant_split is None:
        cant_split = OxmlElement('w:cantSplit')
        tr_pr.append(cant_split)


def _set_cell_designacao_referencias(cell, designacao, referencias=None):
    cell.text = ""

    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT

    run_designacao = p.add_run(str(designacao or ""))
    run_designacao.bold = True
    run_designacao.font.name = "Arial"
    run_designacao.font.size = Pt(8)

    if referencias:
        p_ref = cell.add_paragraph()
        p_ref.alignment = WD_ALIGN_PARAGRAPH.LEFT

        run_label = p_ref.add_run("Referência(s): ")
        run_label.bold = True
        run_label.font.name = "Arial"
        run_label.font.size = Pt(7)

        run_ref = p_ref.add_run(str(referencias))
        run_ref.font.name = "Arial"
        run_ref.font.size = Pt(7)

    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def _adicionar_tabela_eventos_tarefas_word(doc, eventos_info):
    for idx_bloco, info in enumerate(eventos_info):
        evento = info["obj"]

        tabela = doc.add_table(rows=1, cols=10)
        tabela.style = "Table Grid"
        tabela.alignment = WD_TABLE_ALIGNMENT.CENTER
        tabela.autofit = False

        _set_table_fixed_layout(tabela)
        _set_table_width(tabela, 26.7)

        larguras = [1.4, 1.8, 3.4, 6.2, 3.6, 2.4, 2.4, 1.6, 2.4, 1.5]

        for row in tabela.rows:
            _set_row_cant_split(row)
            for idx, largura in enumerate(larguras):
                _set_cell_width(row.cells[idx], largura)
                row.cells[idx].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

        headers = [
            "N.º",
            "Tipo",
            "Grupo",
            "Designação",
            "Local",
            "Início",
            "Prev.\nFim",
            "Efetiv\no",
            "Estado",
            "Fim",
        ]

        for i, header in enumerate(headers):
            cell = tabela.cell(0, i)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            _set_cell_background(cell, "D9D9D9")
            _set_cell_text(
                cell,
                header,
                bold=True,
                align=WD_ALIGN_PARAGRAPH.CENTER,
                font_size=9
            )

        row = tabela.add_row()
        _set_row_cant_split(row)
        cells = row.cells

        for i, largura in enumerate(larguras):
            _set_cell_width(cells[i], largura)
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

        _set_cell_text(cells[0], info["numero_formatado"], align=WD_ALIGN_PARAGRAPH.CENTER, font_size=8)
        _set_cell_text(cells[1], evento.tipo or "", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=8)
        _set_cell_text(cells[2], evento.grupo.nome if evento.grupo else "", font_size=8)
        _set_cell_designacao_referencias(
            cells[3],
            evento.designacao,
            evento.referencias
        )
        _set_cell_text(cells[4], evento.local or "", font_size=8)
        _set_cell_text(
            cells[5],
            evento.data_hora_inicio.strftime("%d/%m/%Y\n%H:%M") if evento.data_hora_inicio else "",
            align=WD_ALIGN_PARAGRAPH.CENTER,
            font_size=8
        )
        _set_cell_text(
            cells[6],
            evento.previsao_fim.strftime("%d/%m/%Y\n%H:%M") if evento.previsao_fim else "",
            align=WD_ALIGN_PARAGRAPH.CENTER,
            font_size=8
        )
        _set_cell_text(cells[7], info["efetivo_texto"], align=WD_ALIGN_PARAGRAPH.CENTER, font_size=8)
        _set_cell_text(cells[8], evento.estado or "", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=8)
        _set_cell_text(
            cells[9],
            evento.data_hora_fim.strftime("%d/%m/%Y\n%H:%M") if evento.data_hora_fim else "",
            align=WD_ALIGN_PARAGRAPH.CENTER,
            font_size=8
        )

        # Estado sem fundo em qualquer situação
        pass

        # -------------------------------------------------
        # LINHA 1: MEIOS EMPREGUES
        # -------------------------------------------------
        if evento.meios_empregues:
            row_meios = tabela.add_row()
            _set_row_cant_split(row_meios)

            merged = row_meios.cells[0]
            for i in range(1, 10):
                merged = merged.merge(row_meios.cells[i])

            _set_cell_background(row_meios.cells[0], "F7F7F7")
            _set_cell_text(
                row_meios.cells[0],
                f"Meios empregues: {evento.meios_empregues}",
                font_size=8
            )

        # -------------------------------------------------
        # LINHA 2: SOIS
        # -------------------------------------------------
        texto_sois = []

        if evento.entidade_apoiada:
            texto_sois.append(f"Entidade apoiada: {evento.entidade_apoiada}")

        if evento.referencia_externa:
            texto_sois.append(f"Ref. processo: {evento.referencia_externa}")

        if texto_sois:
            row_sois = tabela.add_row()
            _set_row_cant_split(row_sois)

            merged = row_sois.cells[0]
            for i in range(1, 10):
                merged = merged.merge(row_sois.cells[i])

            _set_cell_background(row_sois.cells[0], "FCE4D6")
            _set_cell_text(
                row_sois.cells[0],
                " | ".join(texto_sois),
                font_size=8
            )

        # -------------------------------------------------
        # LINHA 3: MULTIMÉDIA (FORMATO IGUAL AO HTML)
        # -------------------------------------------------
        tem_multimedia = (
                bool(evento.link_fotos) or
                evento.publicacao_interna == "Sim" or
                evento.publicacao_externa == "Sim" or
                bool(evento.link_publicacao_interna) or
                bool(evento.link_publicacao_externa)
        )

        if tem_multimedia:
            row_multi = tabela.add_row()
            _set_row_cant_split(row_multi)

            merged = row_multi.cells[0]
            for i in range(1, 10):
                merged = merged.merge(row_multi.cells[i])

            cell = row_multi.cells[0]
            _set_cell_background(cell, "DDEBF7")
            cell.text = ""

            primeira_linha = True

            # ---------------------------
            # LINK FOTOS
            # ---------------------------
            if evento.link_fotos:
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT

                run = p.add_run(f"Link Fotos: {evento.link_fotos}")
                run.font.name = "Arial"
                run.font.size = Pt(8)

                primeira_linha = False

            # ---------------------------
            # PUBLICAÇÃO INTERNA
            # ---------------------------
            if evento.publicacao_interna == "Sim" or evento.link_publicacao_interna:
                p = cell.add_paragraph() if not primeira_linha else cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT

                partes = []

                if evento.publicacao_interna == "Sim":
                    partes.append("Publicação interna: Sim")

                if evento.link_publicacao_interna:
                    partes.append(f"Link: {evento.link_publicacao_interna}")

                run = p.add_run(" | ".join(partes))
                run.font.name = "Arial"
                run.font.size = Pt(8)

                primeira_linha = False

            # ---------------------------
            # PUBLICAÇÃO EXTERNA
            # ---------------------------
            if evento.publicacao_externa == "Sim" or evento.link_publicacao_externa:
                p = cell.add_paragraph() if not primeira_linha else cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT

                partes = []

                if evento.publicacao_externa == "Sim":
                    partes.append("Publicação externa: Sim")

                if evento.link_publicacao_externa:
                    partes.append(f"Link: {evento.link_publicacao_externa}")

                run = p.add_run(" | ".join(partes))
                run.font.name = "Arial"
                run.font.size = Pt(8)

        if idx_bloco < len(eventos_info) - 1:
            doc.add_paragraph("")


def _formatar_numero_evento_tarefa(obj):
    if not obj or not obj.numero or not obj.data_hora_inicio:
        return ""
    return f"{obj.numero:02d}/{str(obj.data_hora_inicio.year)[-2:]}"


def _proximo_numero_evento_tarefa(ano=None):
    if not ano:
        ano = timezone.localdate().year

    ultimo = GestaoEventosTarefas.objects.filter(
        data_hora_inicio__year=ano
    ).order_by("-numero").first()

    return (ultimo.numero + 1) if ultimo and ultimo.numero else 1


def _pessoas_elegiveis_grupo():
    return PessoaVinculada.objects.filter(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
        user__pessoa_vinculada_identificacao__em_formacao=False,
        user__pessoa_vinculada_colocacao__subunidade__isnull=False,
        conta_administrativa=False,
    ).distinct().order_by(
        "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa"
    )


def _user_e_admin_ou_admin_gestao_eventos(user):
    return user.groups.filter(
        name__in=[
            "ADMIN Administradores",
            "UNIDADE - Gestão de Eventos e Tarefas - Administração",
        ]
    ).exists()


def _user_pode_ver_bloco_sois(user):
    return user.groups.filter(
        name__in=[
            "ADMIN Administradores",
            "EM SOIS",
        ]
    ).exists()


def _user_pode_ver_bloco_multimedia(user):
    return user.groups.filter(
        name__in=[
            "ADMIN Administradores",
            "EM SOIS",
            "EM SOIS Multimédia",
        ]
    ).exists()


def _user_pessoa_vinculada(user):
    return PessoaVinculada.objects.filter(user=user).first()


def _grupos_user_gestao_eventos(user, evento=None):
    # ADMIN Administradores vê sempre todos os grupos
    if user.groups.filter(name="ADMIN Administradores").exists():
        return GestaoEventosTarefasGrupos.objects.all().order_by("nome")

    # EM SOIS e EM SOIS Multimédia:
    # ao editar, veem todos os grupos
    if evento and user.groups.filter(name__in=["EM SOIS", "EM SOIS Multimédia"]).exists():
        return GestaoEventosTarefasGrupos.objects.all().order_by("nome")

    pessoa = _user_pessoa_vinculada(user)
    if not pessoa:
        return GestaoEventosTarefasGrupos.objects.none()

    grupos_ids = (
        GestaoEventosTarefasGruposPessoas.objects.filter(
            pessoas=pessoa
        )
        .values_list("grupo_id", flat=True)
    )

    return GestaoEventosTarefasGrupos.objects.filter(
        id__in=grupos_ids
    ).order_by("nome")


def _user_pode_gerir_evento(user, evento):
    # Admins gerais e admins do módulo
    if _user_e_admin_ou_admin_gestao_eventos(user):
        return True

    # SOIS e SOIS Multimédia podem gerir todas as tarefas
    if user.groups.filter(name__in=["EM SOIS", "EM SOIS Multimédia"]).exists():
        return True

    # Restantes utilizadores: só as tarefas do grupo a que pertencem
    pessoa = _user_pessoa_vinculada(user)
    if not pessoa or not evento or not evento.grupo_id:
        return False

    return GestaoEventosTarefasGruposPessoas.objects.filter(
        grupo=evento.grupo,
        pessoas=pessoa
    ).exists()


# =========================================================
# Administração - Grupos
# =========================================================

@login_required(login_url="/login/")
@user_passes_test(admin_unidade_gestao_eventos_tarefas_administracao, login_url='/acesso_negado/')
def unidade_gestao_eventos_tarefas_administracao(request):
    grupos = GestaoEventosTarefasGrupos.objects.all().order_by("nome")

    totais_pessoas = {}
    for grupo in grupos:
        rel = GestaoEventosTarefasGruposPessoas.objects.filter(grupo=grupo).first()
        totais_pessoas[grupo.id] = rel.pessoas.count() if rel else 0

    pessoas_por_grupo = {}

    for grupo in grupos:
        rel = GestaoEventosTarefasGruposPessoas.objects.filter(grupo=grupo).first()
        if rel:
            pessoas_por_grupo[grupo.id] = rel.pessoas.all().order_by(
                "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa"
            )
        else:
            pessoas_por_grupo[grupo.id] = []

    context = {
        "grupos": grupos,
        "totais_pessoas": totais_pessoas,
        "pessoas_por_grupo": pessoas_por_grupo,

    }
    return render(
        request,
        'unidade/gestao_eventos_tarefas/administracao/index.html',
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_gestao_eventos_tarefas_administracao, login_url='/acesso_negado/')
def unidade_gestao_eventos_tarefas_modal_grupo(request, grupo_id=None):
    grupo = None

    if grupo_id:
        grupo = get_object_or_404(GestaoEventosTarefasGrupos, id=grupo_id)

    context = {
        "grupo": grupo
    }

    html = render_to_string(
        "unidade/gestao_eventos_tarefas/administracao/modals/modal_grupo.html",
        context,
        request=request
    )

    return JsonResponse({"html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_gestao_eventos_tarefas_administracao, login_url='/acesso_negado/')
def unidade_gestao_eventos_tarefas_guardar_grupo(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "erro": "Método inválido."}, status=400)

    grupo_id = request.POST.get("id")
    nome = (request.POST.get("nome") or "").strip()

    if not nome:
        return JsonResponse({"success": False, "erro": "O nome do grupo é obrigatório."}, status=400)

    if grupo_id:
        grupo = get_object_or_404(GestaoEventosTarefasGrupos, id=grupo_id)
    else:
        grupo = GestaoEventosTarefasGrupos()

    grupo.nome = nome
    grupo.save()

    return JsonResponse({"success": True})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_gestao_eventos_tarefas_administracao, login_url='/acesso_negado/')
def unidade_gestao_eventos_tarefas_apagar_grupo(request, grupo_id):
    if request.method != "POST":
        return JsonResponse({"success": False, "erro": "Método inválido."}, status=400)

    grupo = get_object_or_404(GestaoEventosTarefasGrupos, id=grupo_id)
    grupo.delete()

    return JsonResponse({"success": True})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_gestao_eventos_tarefas_administracao, login_url='/acesso_negado/')
def unidade_gestao_eventos_tarefas_modal_grupo_pessoas(request, grupo_id):
    grupo = get_object_or_404(GestaoEventosTarefasGrupos, id=grupo_id)

    rel, _ = GestaoEventosTarefasGruposPessoas.objects.get_or_create(
        grupo=grupo
    )

    pessoas_grupo = rel.pessoas.all().order_by(
        "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa"
    )

    pessoas = _pessoas_elegiveis_grupo().exclude(
        id__in=pessoas_grupo.values_list("id", flat=True)
    )

    context = {
        "grupo": grupo,
        "pessoas_grupo": pessoas_grupo,
        "pessoas": pessoas,
    }

    html = render_to_string(
        "unidade/gestao_eventos_tarefas/administracao/modals/modal_grupo_pessoas.html",
        context,
        request=request
    )

    return JsonResponse({"html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_gestao_eventos_tarefas_administracao, login_url='/acesso_negado/')
def unidade_gestao_eventos_tarefas_adicionar_pessoa_grupo(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "erro": "Método inválido."}, status=400)

    grupo_id = request.POST.get("grupo")
    pessoa_id = request.POST.get("pessoa")

    if not grupo_id or not pessoa_id:
        return JsonResponse({"success": False, "erro": "Dados em falta."}, status=400)

    rel, _ = GestaoEventosTarefasGruposPessoas.objects.get_or_create(
        grupo_id=grupo_id
    )

    rel.pessoas.add(pessoa_id)

    return JsonResponse({"success": True})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_gestao_eventos_tarefas_administracao, login_url='/acesso_negado/')
def unidade_gestao_eventos_tarefas_remover_pessoa_grupo(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "erro": "Método inválido."}, status=400)

    grupo_id = request.POST.get("grupo")
    pessoa_id = request.POST.get("pessoa")

    if not grupo_id or not pessoa_id:
        return JsonResponse({"success": False, "erro": "Dados em falta."}, status=400)

    rel = get_object_or_404(GestaoEventosTarefasGruposPessoas, grupo_id=grupo_id)
    rel.pessoas.remove(pessoa_id)

    return JsonResponse({"success": True})


# =========================================================
# Gestão - Eventos/Tarefas
# =========================================================

@login_required(login_url="/login/")
@user_passes_test(admin_unidade_gestao_eventos_tarefas, login_url='/acesso_negado/')
def unidade_gestao_eventos_tarefas(request):
    ano_atual = timezone.localdate().year

    ano_param = request.GET.get("ano")
    mostrar = request.GET.get("mostrar", "ativos")

    try:
        ano = int(ano_param) if ano_param else ano_atual
    except (TypeError, ValueError):
        ano = ano_atual

    anos = anos_aplicacao()

    eventos = GestaoEventosTarefas.objects.select_related(
        "grupo",
        "criado_por__user__pessoa_vinculada_identificacao__posto_categoria_civil",
        "criado_por__user__pessoa_vinculada_identificacao__forma_prestacao_servico",
        "criado_por__user__pessoa_vinculada_identificacao__situacao_geral",
        "criado_por__user__pessoa_vinculada_carreira_qualificacao__arma_servico",
    ).filter(
        data_hora_inicio__year=ano
    ).order_by("-data_hora_inicio", "-numero", "-id")

    if mostrar == "ativos":
        eventos = eventos.exclude(estado="Concluído")
    elif mostrar == "concluidos":
        eventos = eventos.filter(estado="Concluído")

    numeros_formatados = {}
    permissoes_gestao_evento = {}

    for evento in eventos:
        numeros_formatados[evento.id] = _formatar_numero_evento_tarefa(evento)
        permissoes_gestao_evento[evento.id] = _user_pode_gerir_evento(request.user, evento)

    context = {
        "eventos": eventos,
        "numeros_formatados": numeros_formatados,
        "permissoes_gestao_evento": permissoes_gestao_evento,
        "ano": ano,
        "anos": anos,
        "mostrar": mostrar,
        "admin_eventos": admin_unidade_gestao_eventos_tarefas_administracao(request.user),
        "pode_ver_admin_grupos": _user_e_admin_ou_admin_gestao_eventos(request.user),
    }

    return render(
        request,
        'unidade/gestao_eventos_tarefas/index.html',
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_gestao_eventos_tarefas, login_url='/acesso_negado/')
def unidade_gestao_eventos_tarefas_modal_evento(request, evento_id=None):
    evento = None

    if evento_id:
        evento = get_object_or_404(GestaoEventosTarefas, id=evento_id)

        if not _user_pode_gerir_evento(request.user, evento):
            return JsonResponse({"success": False, "erro": "Sem permissão."}, status=403)

    grupos = _grupos_user_gestao_eventos(request.user, evento=evento)

    if evento and evento.grupo_id and not grupos.filter(id=evento.grupo_id).exists():
        grupos_ids = list(grupos.values_list("id", flat=True))
        grupos_ids.append(evento.grupo_id)

        grupos = GestaoEventosTarefasGrupos.objects.filter(
            id__in=grupos_ids
        ).order_by("nome")

    ano_referencia = evento.data_hora_inicio.year if evento and evento.data_hora_inicio else timezone.localdate().year
    proximo_numero = _proximo_numero_evento_tarefa(ano_referencia)

    context = {
        "evento": evento,
        "grupos": grupos,
        "proximo_numero": proximo_numero,
        "agora": timezone.localtime(),
        "pode_ver_bloco_sois": _user_pode_ver_bloco_sois(request.user),
        "pode_ver_bloco_multimedia": _user_pode_ver_bloco_multimedia(request.user),
    }

    return render(
        request,
        "unidade/gestao_eventos_tarefas/modals/modal_evento_tarefa_form.html",
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_gestao_eventos_tarefas, login_url='/acesso_negado/')
def unidade_gestao_eventos_tarefas_guardar_evento(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "erro": "Método inválido."}, status=400)

    evento_id = request.POST.get("evento_id")

    if evento_id:
        evento = get_object_or_404(GestaoEventosTarefas, id=evento_id)

        if not _user_pode_gerir_evento(request.user, evento):
            return JsonResponse({"success": False, "erro": "Sem permissão."}, status=403)
    else:
        evento = GestaoEventosTarefas(criado_por=_user_pessoa_vinculada(request.user))

    grupos_user = _grupos_user_gestao_eventos(request.user)

    numero = request.POST.get("numero")
    tipo = request.POST.get("tipo")
    grupo_id = request.POST.get("grupo")
    designacao = (request.POST.get("designacao") or "").strip()
    referencias = request.POST.get("referencias") or ""
    local = (request.POST.get("local") or "").strip()

    data_hora_inicio_raw = request.POST.get("data_hora_inicio")
    previsao_fim_raw = request.POST.get("previsao_fim")
    data_hora_fim_raw = request.POST.get("data_hora_fim")

    efetivo_oficiais = request.POST.get("efetivo_oficiais") or 0
    efetivo_sargentos = request.POST.get("efetivo_sargentos") or 0
    efetivo_pracas = request.POST.get("efetivo_pracas") or 0
    efetivo_civis = request.POST.get("efetivo_civis") or 0
    meios_empregues = request.POST.get("meios_empregues") or ""
    estado = request.POST.get("estado")
    observacoes = request.POST.get("observacoes") or ""

    pode_ver_bloco_sois = _user_pode_ver_bloco_sois(request.user)
    pode_ver_bloco_multimedia = _user_pode_ver_bloco_multimedia(request.user)

    if not numero or not tipo or not grupo_id or not designacao or not local or not data_hora_inicio_raw or not estado:
        return JsonResponse({"success": False, "erro": "Preencha todos os campos obrigatórios."}, status=400)

    try:
        numero = int(numero)
        efetivo_oficiais = int(efetivo_oficiais)
        efetivo_sargentos = int(efetivo_sargentos)
        efetivo_pracas = int(efetivo_pracas)
        efetivo_civis = int(efetivo_civis)

        data_hora_inicio = _parse_datetime_local(data_hora_inicio_raw)
        previsao_fim = _parse_datetime_local(previsao_fim_raw)
        data_hora_fim = _parse_datetime_local(data_hora_fim_raw)

    except (TypeError, ValueError):
        return JsonResponse({
            "success": False,
            "erro": "Verifique os campos numéricos e os campos de data/hora."
        }, status=400)

    if numero <= 0:
        return JsonResponse({"success": False, "erro": "O número tem de ser superior a zero."}, status=400)

    if min(efetivo_oficiais, efetivo_sargentos, efetivo_pracas, efetivo_civis) < 0:
        return JsonResponse({"success": False, "erro": "Os efetivos não podem ser negativos."}, status=400)

    pode_escolher_qualquer_grupo = False

    if request.user.groups.filter(name="ADMIN Administradores").exists():
        pode_escolher_qualquer_grupo = True

    if evento_id and request.user.groups.filter(name__in=["EM SOIS", "EM SOIS Multimédia"]).exists():
        pode_escolher_qualquer_grupo = True

    if not grupos_user.filter(id=grupo_id).exists() and not pode_escolher_qualquer_grupo:
        return JsonResponse(
            {"success": False, "erro": "Só pode selecionar grupos aos quais está atribuído."},
            status=403
        )

    evento.numero = numero
    evento.tipo = tipo
    evento.grupo_id = grupo_id
    evento.designacao = designacao
    evento.referencias = referencias
    evento.local = local
    evento.data_hora_inicio = data_hora_inicio
    evento.efetivo_oficiais = efetivo_oficiais
    evento.efetivo_sargentos = efetivo_sargentos
    evento.efetivo_pracas = efetivo_pracas
    evento.efetivo_civis = efetivo_civis
    evento.meios_empregues = meios_empregues
    evento.previsao_fim = previsao_fim
    evento.estado = estado
    evento.data_hora_fim = data_hora_fim
    evento.observacoes = observacoes

    if pode_ver_bloco_sois:
        evento.entidade_apoiada = request.POST.get("entidade_apoiada") or ""
        evento.referencia_externa = request.POST.get("referencia_externa") or ""
    else:
        if not evento_id:
            evento.entidade_apoiada = ""
            evento.referencia_externa = ""

    if pode_ver_bloco_multimedia:
        evento.link_fotos = request.POST.get("link_fotos") or ""
        evento.publicacao_interna = request.POST.get("publicacao_interna") or "Não"
        evento.link_publicacao_interna = request.POST.get("link_publicacao_interna") or ""
        evento.publicacao_externa = request.POST.get("publicacao_externa") or "Não"
        evento.link_publicacao_externa = request.POST.get("link_publicacao_externa") or ""
    else:
        if not evento_id:
            evento.link_fotos = ""
            evento.publicacao_interna = "Não"
            evento.link_publicacao_interna = ""
            evento.publicacao_externa = "Não"
            evento.link_publicacao_externa = ""

    try:
        evento.full_clean()
        evento.save()
    except Exception as e:
        return JsonResponse({"success": False, "erro": str(e)}, status=400)

    return JsonResponse({"success": True})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_gestao_eventos_tarefas, login_url='/acesso_negado/')
def unidade_gestao_eventos_tarefas_apagar_evento_modal(request, evento_id):
    evento = get_object_or_404(GestaoEventosTarefas, id=evento_id)

    if not _user_pode_gerir_evento(request.user, evento):
        return JsonResponse({"success": False, "erro": "Sem permissão."}, status=403)

    context = {
        "evento": evento
    }

    return render(
        request,
        "unidade/gestao_eventos_tarefas/modals/modal_evento_tarefa_delete.html",
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_gestao_eventos_tarefas, login_url='/acesso_negado/')
def unidade_gestao_eventos_tarefas_apagar_evento(request, evento_id):
    if request.method != "POST":
        return JsonResponse({"success": False, "erro": "Método inválido."}, status=400)

    evento = get_object_or_404(GestaoEventosTarefas, id=evento_id)

    if not _user_pode_gerir_evento(request.user, evento):
        return JsonResponse({"success": False, "erro": "Sem permissão."}, status=403)

    evento.delete()

    return JsonResponse({"success": True})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_gestao_eventos_tarefas, login_url='/acesso_negado/')
def unidade_gestao_eventos_tarefas_preview(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "erro": "Método inválido."}, status=400)

    eventos_ids = _parse_eventos_ids_post(request)

    if not eventos_ids:
        return JsonResponse({"success": False, "erro": "Não existem eventos visíveis para exportar."}, status=400)

    eventos_info = _obter_eventos_exportacao(request, eventos_ids)

    context = {
        "eventos_info": eventos_info,
        "eventos_ids_txt": ",".join(str(x) for x in eventos_ids),
        "total_eventos": len(eventos_info),
        "data_exportacao": timezone.localtime(),
    }

    return render(
        request,
        "unidade/gestao_eventos_tarefas/eventos_tarefas_preview.html",
        context
    )


def _adicionar_cabecalho_relatorio_eventos_word(doc):
    tabela_topo = doc.add_table(rows=1, cols=1)
    tabela_topo.alignment = WD_TABLE_ALIGNMENT.CENTER
    tabela_topo.autofit = False
    _set_table_fixed_layout(tabela_topo)
    _set_table_width(tabela_topo, 26.7)

    cell = tabela_topo.cell(0, 0)
    cell.text = ""

    p1 = cell.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p1.add_run("REGIMENTO DE TRANSMISSÕES")
    _set_run_font(r1, size=20, bold=True)

    p2 = cell.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = p2.add_run(
        f"RELATÓRIO DE EVENTOS E TAREFAS EM {timezone.localtime().strftime('%d/%m/%Y')}"
    )
    _set_run_font(r2, size=12, bold=False)

    doc.add_paragraph("")


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_gestao_eventos_tarefas, login_url='/acesso_negado/')
def unidade_gestao_eventos_tarefas_exportar_word(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "erro": "Método inválido."}, status=400)

    eventos_ids = _parse_eventos_ids_post(request)

    if not eventos_ids:
        return JsonResponse({"success": False, "erro": "Não existem eventos visíveis para exportar."}, status=400)

    eventos_info = _obter_eventos_exportacao(request, eventos_ids)

    doc = Document()

    sec = doc.sections[0]
    sec.orientation = WD_ORIENT.LANDSCAPE

    sec.page_width = Mm(297)
    sec.page_height = Mm(210)

    sec.top_margin = Mm(15)
    sec.bottom_margin = Mm(15)
    sec.left_margin = Mm(15)
    sec.right_margin = Mm(15)

    estilo_normal = doc.styles["Normal"]
    estilo_normal.font.name = "Arial"
    estilo_normal.font.size = Pt(10)

    _adicionar_cabecalho_relatorio_eventos_word(doc)

    _adicionar_tabela_eventos_tarefas_word(doc, eventos_info)

    output = BytesIO()
    doc.save(output)
    output.seek(0)

    nome_ficheiro = f"Eventos_Tarefas_{timezone.localtime().strftime('%Y%m%d_%H%M')}.docx"

    response = HttpResponse(
        output.getvalue(),
        content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
    response["Content-Disposition"] = f'attachment; filename="{nome_ficheiro}"'
    return response
