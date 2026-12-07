from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.permissoes import admin_comando_secr_cmd
from datetime import datetime
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Q
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.anos import anos_aplicacao


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_externas(request):
    ano_atual = int(datetime.now().year)
    anos = anos_aplicacao()

    get_ano = request.GET.get('get_ano')

    if get_ano != '' and get_ano is not None:
        ano_escolhido = int(get_ano)
    else:
        ano_escolhido = int(timezone.now().year)

    guias_marcha = GuiasMarchaExternas.objects.filter(Q(data_hora_apresentacao__year=ano_escolhido) & Q(curso_formacao=False)).order_by('-data_hora_apresentacao', '-origem')
    guias_marcha_curso_formacao = GuiasMarchaExternas.objects.filter(Q(data_hora_apresentacao__year=ano_escolhido) & Q(curso_formacao=True)).order_by('-data_hora_apresentacao', '-origem')

    context = {
        'anos': anos,
        'ano_escolhido': ano_escolhido,
        'guias_marcha': guias_marcha,
        'guias_marcha_curso_formacao': guias_marcha_curso_formacao,
    }
    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/externas/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_externas_adicionar(request):
    feriados_anuais = FeriadosGlobal.objects.all()

    adicionar_gm = 1

    form = GuiasMarchaExternaForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Guia de Marcha Externa adicionada com sucesso')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_externas"))

    context = {
        'form': form,
        'adicionar_gm': adicionar_gm,
        'feriados_anuais': feriados_anuais,
    }
    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/externas/guia_marcha.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_externas_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()

    editar_gm = 1

    gm_externas = get_object_or_404(GuiasMarchaExternas, id=pk)

    form = GuiasMarchaExternaForm(request.POST or None, request.FILES or None, instance=gm_externas)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Guia de Marcha Externa editada com sucesso')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_externas"))

    context = {
        'feriados_anuais': feriados_anuais,
        'editar_gm': editar_gm,
        'form': form,
        'gm_externas': gm_externas,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/externas/guia_marcha.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_externas_apagar(request, pk=None):
    gm_externas = get_object_or_404(GuiasMarchaExternas, id=pk).delete()
    context = {
        'gm_externas': gm_externas,
    }
    return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_externas"))


def parse_datetime_str(data_str):
    """
    Converte 'dd/mm/yyyy' ou 'dd/mm/yyyy hh:mm' para datetime
    """
    if not data_str:
        return None
    try:
        if " " in data_str:
            return datetime.strptime(data_str, "%d/%m/%Y %H:%M")
        else:
            return datetime.strptime(data_str, "%d/%m/%Y")
    except Exception:
        return None


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_externas_seccao_formacao(request, pk=None):
    """
    Mostra todas as guias de marcha (FormandosFormacaoEmCurso)
    com dados preenchidos e que ainda não foram fechadas.
    """
    hoje = timezone.now().date()
    ano_corrente = hoje.year
    ano_anterior = ano_corrente - 1

    # 🔹 Cursos disponíveis no filtro
    cursos_qs = (
        FormacaoEmCurso.objects
        .filter(pfa__pfa__ano__in=[ano_anterior, ano_corrente])
        .select_related('pfa', 'pfa__oferta_formativa', 'pfa__pfa')
        .order_by('-pfa__pfa__ano', '-pfa__data_inicio')
        .distinct()
    )

    cursos_opcoes = []
    for c in cursos_qs:
        pfa = c.pfa
        oferta = getattr(pfa.oferta_formativa, "designacao_abreviada", None) or getattr(
            pfa.oferta_formativa, "designacao", "")
        label = f"{pfa.numero} - {oferta} ({pfa.data_inicio:%d/%m/%Y} a {pfa.data_fim:%d/%m/%Y})"
        cursos_opcoes.append({"id": c.id, "label": label, "ano": getattr(pfa.pfa, "ano", None)})

    curso_id = request.GET.get("curso")
    linhas_tabela = []
    curso_label = None

    # 🔹 Se há filtro por curso
    if curso_id:
        curso_sel = cursos_qs.filter(id=curso_id).first()
        if curso_sel:
            formandos_qs = FormandosFormacaoEmCurso.objects.filter(
                formacao_em_curso=curso_sel,
                user__isnull=False,
                secr_cmd_fecho=False
            )
            pfa = curso_sel.pfa
            oferta = getattr(pfa.oferta_formativa, "designacao_abreviada", None) or getattr(
                pfa.oferta_formativa, "designacao", "")
            curso_label = f"{pfa.numero} - {oferta} ({pfa.data_inicio:%d/%m/%Y} a {pfa.data_fim:%d/%m/%Y})"
        else:
            formandos_qs = []
    else:
        # 🔹 Por defeito: cursos deste ano e ano anterior, sem fecho
        formandos_qs = (
            FormandosFormacaoEmCurso.objects
            .filter(
                formacao_em_curso__pfa__pfa__ano__in=[ano_anterior, ano_corrente],
                user__isnull=False,
                secr_cmd_fecho=False
            )
            .order_by(
                '-formacao_em_curso__pfa__data_inicio',
                '-data_apresentacao'
            )
        )

    # 🔹 Construir linhas
    for f in formandos_qs.select_related(
            'formacao_em_curso__pfa__oferta_formativa',
            'user__pessoa_vinculada'):
        perfil = FormandosPerfil.objects.filter(user=f.user).select_related('ueo').first()
        if not perfil:
            continue

        # Só lista se houver dados de guia
        if not (f.nr_guia_marcha or f.data_apresentacao or f.data_fecho or f.guia_marcha_observacoes):
            continue

        pfa = f.formacao_em_curso.pfa
        oferta = getattr(pfa.oferta_formativa, "designacao_abreviada", None) or getattr(
            pfa.oferta_formativa, "designacao", "")
        curso_nome = f"{pfa.numero} - {oferta} ({pfa.data_inicio:%d/%m/%Y} a {pfa.data_fim:%d/%m/%Y})"

        identificacao = (
            f.user.pessoa_vinculada.nim_posto_forma_arma_nome
            if getattr(f.user, "pessoa_vinculada", None)
            else "—"
        )

        # calcula se está atrasada: fecho < hoje e ainda não fechada
        fecho_dt = f.data_fecho
        atrasada = False
        if fecho_dt:
            try:
                fecho_date = fecho_dt.date()
            except Exception:
                fecho_date = None
            atrasada = (fecho_date is not None) and (fecho_date < hoje) and (not f.secr_cmd_fecho)

        linhas_tabela.append({
            "curso": curso_nome,
            "identificacao": identificacao,
            "ueo": getattr(perfil.ueo, "nome", None),
            "nr_guia": f.nr_guia_marcha or "—",
            "data_apres": f.data_apresentacao,
            "data_fecho": f.data_fecho,
            "obs": f.guia_marcha_observacoes or "—",
            "fechado": f.secr_cmd_fecho,
            "numero_os": f.secr_cmd_fecho_os or "",
            "data_publicacao_os": f.secr_cmd_fecho_os_data or "",
            "id": f.id,
            "atrasada": atrasada,
        })

    context = {
        "cursos_opcoes": cursos_opcoes,
        "curso_selecionado_id": curso_id or "",
        "curso_selecionado_label": curso_label,
        "linhas": linhas_tabela,
        "data_hoje": hoje,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/externas/seccao_formacao.html', context)


@login_required(login_url="/login/")
def comando_secr_cmd_gestao_guias_marcha_externas_seccao_formacao_editar(request):
    """
    Atualiza os campos de fecho (secr_cmd_fecho, O.S. e data publicação)
    """
    if request.method == "POST":
        id_ = request.POST.get("id")
        try:
            formando = FormandosFormacaoEmCurso.objects.get(id=id_)
        except FormandosFormacaoEmCurso.DoesNotExist:
            return JsonResponse({"success": False, "error": "Formando não encontrado."}, status=404)

        formando.secr_cmd_fecho = request.POST.get("fechada") == "true"
        formando.secr_cmd_fecho_os = request.POST.get("numero_os")
        formando.secr_cmd_fecho_os_data = parse_datetime_str(request.POST.get("data_publicacao_os"))

        formando.save()
        return JsonResponse({"success": True})

    return JsonResponse({"success": False}, status=400)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_externas_seccao_formacao_arquivo(request):
    """
    Mostra todas as guias de marcha (FormandosFormacaoEmCurso)
    do ano atual e do ano anterior, incluindo fechadas.
    """
    hoje = timezone.now().date()
    ano_corrente = hoje.year
    ano_anterior = ano_corrente - 1

    # 🔹 Cursos disponíveis
    cursos_qs = (
        FormacaoEmCurso.objects
        .filter(pfa__pfa__ano__in=[ano_anterior, ano_corrente])
        .select_related('pfa', 'pfa__oferta_formativa', 'pfa__pfa')
        .order_by('-pfa__pfa__ano', '-pfa__data_inicio')
        .distinct()
    )

    cursos_opcoes = []
    for c in cursos_qs:
        pfa = c.pfa
        oferta = getattr(pfa.oferta_formativa, "designacao_abreviada", None) or getattr(
            pfa.oferta_formativa, "designacao", "")
        label = f"{pfa.numero} - {oferta} ({pfa.data_inicio:%d/%m/%Y} a {pfa.data_fim:%d/%m/%Y})"
        cursos_opcoes.append({"id": c.id, "label": label, "ano": getattr(pfa.pfa, "ano", None)})

    curso_id = request.GET.get("curso")
    linhas_tabela = []
    curso_label = None

    # 🔹 Filtrar por curso (se houver)
    if curso_id:
        curso_sel = cursos_qs.filter(id=curso_id).first()
        if curso_sel:
            formandos_qs = FormandosFormacaoEmCurso.objects.filter(
                formacao_em_curso=curso_sel,
                user__isnull=False
            )
            pfa = curso_sel.pfa
            oferta = getattr(pfa.oferta_formativa, "designacao_abreviada", None) or getattr(
                pfa.oferta_formativa, "designacao", "")
            curso_label = f"{pfa.numero} - {oferta} ({pfa.data_inicio:%d/%m/%Y} a {pfa.data_fim:%d/%m/%Y})"
        else:
            formandos_qs = []
    else:
        formandos_qs = (
            FormandosFormacaoEmCurso.objects
            .filter(
                formacao_em_curso__pfa__pfa__ano__in=[ano_anterior, ano_corrente],
                user__isnull=False
            )
        )

    for f in formandos_qs.select_related('formacao_em_curso__pfa__oferta_formativa', 'user__pessoa_vinculada'):
        perfil = FormandosPerfil.objects.filter(user=f.user).select_related('ueo').first()
        if not perfil:
            continue

        # Só lista se houver dados de guia
        if not (f.nr_guia_marcha or f.data_apresentacao or f.data_fecho or f.guia_marcha_observacoes):
            continue

        pfa = f.formacao_em_curso.pfa
        oferta = getattr(pfa.oferta_formativa, "designacao_abreviada", None) or getattr(
            pfa.oferta_formativa, "designacao", "")
        curso_nome = f"{pfa.numero} - {oferta} ({pfa.data_inicio:%d/%m/%Y} a {pfa.data_fim:%d/%m/%Y})"

        identificacao = (
            f.user.pessoa_vinculada.nim_posto_forma_arma_nome
            if getattr(f.user, "pessoa_vinculada", None)
            else "—"
        )

        # Determinar se está atrasada
        atrasada = False
        if f.data_fecho:
            try:
                fecho_date = f.data_fecho.date()
                atrasada = (fecho_date < hoje and not f.secr_cmd_fecho)
            except Exception:
                pass

        linhas_tabela.append({
            "curso": curso_nome,
            "identificacao": identificacao,
            "ueo": getattr(perfil.ueo, "nome", None),
            "nr_guia": f.nr_guia_marcha or "—",
            "data_apres": f.data_apresentacao,
            "data_fecho": f.data_fecho,
            "obs": f.guia_marcha_observacoes or "—",
            "fechado": f.secr_cmd_fecho,
            "numero_os": f.secr_cmd_fecho_os or "",
            "data_publicacao_os": f.secr_cmd_fecho_os_data or "",
            "id": f.id,
            "atrasada": atrasada,
        })

    context = {
        "cursos_opcoes": cursos_opcoes,
        "curso_selecionado_id": curso_id or "",
        "curso_selecionado_label": curso_label,
        "linhas": linhas_tabela,
        "data_hoje": hoje,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/externas/seccao_formacao_arquivo.html', context)


@login_required(login_url="/login/")
def comando_secr_cmd_gestao_guias_marcha_externas_seccao_formacao_arquivo_editar(request):
    """
    Atualiza dados de fecho das guias no ARQUIVO.
    Mantém-se dentro da página do arquivo após guardar.
    """
    if request.method == "POST":
        try:
            f_id = request.POST.get("id")
            fechada = request.POST.get("fechada") == "true"
            numero_os = request.POST.get("numero_os")
            data_publicacao_os = request.POST.get("data_publicacao_os")

            f = FormandosFormacaoEmCurso.objects.filter(id=f_id).first()
            if not f:
                return JsonResponse({"success": False, "error": "Formando não encontrado"})

            f.secr_cmd_fecho = fechada
            f.secr_cmd_fecho_os = numero_os
            f.secr_cmd_fecho_os_data = data_publicacao_os or None
            f.save()

            return JsonResponse({"success": True})
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)})

    return JsonResponse({"success": False})
