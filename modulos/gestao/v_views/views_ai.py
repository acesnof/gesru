from django.core.exceptions import ValidationError
from modulos.gestao.verificacao_licencas import dados_verificacao_licenca

from django.contrib import messages
from django.http import HttpResponseRedirect, JsonResponse
from django.db import transaction
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from django.contrib.auth import password_validation, update_session_auth_hash
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import user_passes_test, login_required


# Tema da Aplicaçãor - Editar

@login_required(login_url="/login/")
def area_individual_tema_aplicacao_editar(request, pk=None):
    user = request.user.id
    tema = get_object_or_404(PessoaVinculadaTemaAplicacao, user_id=pk)
    form = PessoaVinculadaTemaAplicacaoForm(request.POST or None, request.FILES or None, instance=tema)

    if request.user.id == tema.user_id and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Tema editado com sucesso!')
        return HttpResponseRedirect(
            reverse("area_individual"))

    context = {
        "user": user,
        "form": form,
        "tema": tema,
    }

    return render(request,
                  'gestao/ai/gestao/aplicacao/editar_tema.html', context)


# Área Individual

@login_required(login_url="/login/")
def area_individual(request):
    return render(request, 'gestao/ai/index.html')


# Área Individual - Perfil
@login_required(login_url="/login/")
def area_individual_perfil(request):
    return render(request, 'gestao/ai/perfil/index.html')


# Área Individual - Perfil - Alterar Password
@login_required(login_url="/login/")
def area_individual_perfil_alterar_password(request):
    form = AlterarPasswordForm(
        user=request.user,
        data=request.POST if request.method == 'POST' else None,
    )
    if request.method == 'POST' and form.is_valid():
        form.save()
        update_session_auth_hash(request, form.user)
        messages.success(request, 'Password alterada com sucesso!')
        return HttpResponseRedirect(reverse("area_individual_perfil"))

    context = {
        'form': form,
        'regras_password': password_validation.password_validators_help_texts(),
        'limite_password': form.fields['new_password1'].max_length,
    }
    return render(request, 'gestao/ai/perfil/alterar_password.html', context)


import calendar
from datetime import timedelta, time
from django.contrib.auth.models import User
from django.shortcuts import render
from datetime import datetime
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils import timezone

MESES_PT = {
    1: "Janeiro", 2: "Fevereiro", 3: "Março", 4: "Abril",
    5: "Maio", 6: "Junho", 7: "Julho", 8: "Agosto",
    9: "Setembro", 10: "Outubro", 11: "Novembro", 12: "Dezembro",
}

DIAS_SEMANA_PT = ["Se", "Te", "Qu", "Qu", "Se", "Sá", "Do"]  # segunda..domingo


def _blank_week():
    days = []
    for idx in range(7):
        days.append({
            "date": None,
            "day": "",
            "in_month": False,
            "is_today": False,
            "is_sat": (idx == 5),
            "is_sun": (idx == 6),
            "is_holiday": False,
            "holidays": [],
            "leave_type": None,
        })
    return {"days": days}


def _build_year_calendar(ano: int, feriados_qs, leave_map=None):
    cal = calendar.Calendar(firstweekday=calendar.MONDAY)

    feriados_por_data = {}
    for f in feriados_qs:
        if not getattr(f, "data", None):
            continue
        feriados_por_data.setdefault(f.data, []).append(f)

    leave_map = leave_map or {}
    today = timezone.localdate()

    meses = []
    for mes in range(1, 13):
        semanas = []

        for week_dates in cal.monthdatescalendar(ano, mes):
            dias = []
            for d in week_dates:
                in_month = (d.month == mes)
                is_sat = (d.weekday() == 5)
                is_sun = (d.weekday() == 6)
                feriados = feriados_por_data.get(d, [])
                is_holiday = (len(feriados) > 0) if in_month else False

                # ✅ férias só dentro do mês (o template dá prioridade a feriados/fds)
                leave_type = leave_map.get(d) if in_month else None

                dias.append({
                    "date": d,
                    "day": d.day if in_month else "",
                    "in_month": in_month,
                    "is_today": (d == today),
                    "is_sat": is_sat,
                    "is_sun": is_sun,
                    "is_holiday": is_holiday,
                    "holidays": feriados if in_month else [],
                    "leave_type": leave_type,
                })

            semanas.append({"days": dias})

        while len(semanas) < 6:
            semanas.append(_blank_week())

        semanas = semanas[:6]

        meses.append({
            "month": mes,
            "name": MESES_PT[mes],
            "weeks": semanas,
        })

    return {
        "year": ano,
        "weekdays": DIAS_SEMANA_PT,
        "months": meses,
    }


def _dias_efetivos_licenca(l):
    if getattr(l, "numero_dias", None):
        return int(l.numero_dias)

    obs = getattr(getattr(l, "artigo", None), "observacoes", "") or ""
    cont = bool(getattr(l, "continuacao_licenca", False))

    if obs == "Artigo referidos a toque de ordem do dia útil anterior" and not cont:
        return int(getattr(l, "dias_uteis_comeca_dia_anterior", 0) or 0)

    if obs == "Artigo referidos a toque de ordem do dia útil anterior" and cont:
        return int(getattr(l, "dias_uteis_comeca_proprio_dia", 0) or 0)

    if obs == "Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)" and not cont:
        return int(getattr(l, "dias_uteis_comeca_proprio_dia", 0) or 0)

    return 0


def _sum_dias(qs):
    total = 0
    for l in qs:
        total += _dias_efetivos_licenca(l)
    return total


def _ferias_urls(licenca, is_militar: bool):
    codigo = getattr(getattr(licenca, "artigo", None), "codigo_artigo", "")
    print_url = f"/gestao/area_individual/gestao/ferias/passaporte/{licenca.id}/imprimir/"

    if is_militar:
        if codigo == "FAAM":
            base = f"/gestao/area_individual/gestao/ferias/ano_anterior/{licenca.id}/"
            return base + "editar/", f"/gestao/area_individual/gestao/ferias/{licenca.id}/apagar/", print_url
        if codigo == "FACM":
            base = f"/gestao/area_individual/gestao/ferias/ano_corrente/{licenca.id}/"
            return base + "editar/", f"/gestao/area_individual/gestao/ferias/{licenca.id}/apagar/", print_url
        if codigo == "FTSM":
            base = f"/gestao/area_individual/gestao/ferias/tempo_servico/{licenca.id}/"
            return base + "editar/", f"/gestao/area_individual/gestao/ferias/{licenca.id}/apagar/", print_url
        if codigo in ("FRVM", "ACTM"):
            base = f"/gestao/area_individual/gestao/ferias/outros/{licenca.id}/"
            return base + "editar/", f"/gestao/area_individual/gestao/ferias/{licenca.id}/apagar/", print_url
    else:
        if codigo == "FAAC":
            base = f"/gestao/area_individual/gestao/ferias/ano_anterior/civis/{licenca.id}/"
            return base + "editar/", f"/gestao/area_individual/gestao/ferias/{licenca.id}/apagar/", print_url
        if codigo == "FACC":
            base = f"/gestao/area_individual/gestao/ferias/ano_corrente/civis/{licenca.id}/"
            return base + "editar/", f"/gestao/area_individual/gestao/ferias/{licenca.id}/apagar/", print_url
        if codigo == "FTSC":
            base = f"/gestao/area_individual/gestao/ferias/tempo_servico/civis/{licenca.id}/"
            return base + "editar/", f"/gestao/area_individual/gestao/ferias/{licenca.id}/apagar/", print_url

    return None, None, print_url


def _iter_dias_marcados_ferias(licenca):
    """
    Regras:
    - Marca só dias entre inicio e fim (intervalo), mas:
      - se começar entre 12:00 e 23:59, não marca o 1º dia
      - nunca marca o último dia
    - devolve um set() de dates para marcar
    """
    if not getattr(licenca, "data_hora_inicio", None) or not getattr(licenca, "data_hora_fim", None):
        return set()

    inicio_dt = licenca.data_hora_inicio
    fim_dt = licenca.data_hora_fim

    inicio_d = inicio_dt.date()
    fim_d = fim_dt.date()

    # se começar >= 12:00, pula o 1º dia
    if inicio_dt.time() >= time(12, 0):
        inicio_d = inicio_d + timedelta(days=1)

    # nunca marca o último dia
    fim_d = fim_d - timedelta(days=1)

    if inicio_d > fim_d:
        return set()

    dias = set()
    d = inicio_d
    while d <= fim_d:
        dias.add(d)
        d += timedelta(days=1)

    return dias


def _build_leave_map(licencas_qs):
    """
    Devolve dict: { date: "faam"|"ftsm"|"facm"|"fout" }
    Se houver sobreposição, mantém o primeiro que aparecer.
    """
    C_FAAM = ("FAAM", "FAAC")
    C_FACM = ("FACM", "FACC")
    C_FTSM = ("FTSM", "FTSC")
    C_FOUT = ("FRVM", "ACTM")

    leave_map = {}

    for l in licencas_qs:
        codigo = getattr(getattr(l, "artigo", None), "codigo_artigo", "") or ""

        if codigo in C_FAAM:
            tipo = "faam"
        elif codigo in C_FTSM:
            tipo = "ftsm"
        elif codigo in C_FACM:
            tipo = "facm"
        elif codigo in C_FOUT:
            tipo = "fout"
        else:
            continue

        for d in _iter_dias_marcados_ferias(l):
            leave_map.setdefault(d, tipo)

    return leave_map


def _calendario_com_licencas(user_id: int, ano: int, feriados_qs):
    """
    Devolve calendario_ano já com leave_map (leave_type em cada dia),
    para o template pintar as férias por tipo.
    """
    inicio_ano = timezone.make_aware(datetime(ano, 1, 1, 0, 0, 0))
    fim_ano = timezone.make_aware(datetime(ano, 12, 31, 23, 59, 59))

    C_FAAM = ("FAAM", "FAAC")
    C_FACM = ("FACM", "FACC")
    C_FTSM = ("FTSM", "FTSC")
    C_FOUT = ("FRVM", "ACTM")
    CODIGOS_TODOS = (C_FAAM + C_FACM + C_FTSM + C_FOUT)

    licencas_para_cal = (
        PessoaVinculadaSituacaoDiariaIndividual.objects
        .filter(
            user_id=user_id,
            artigo__codigo_artigo__in=CODIGOS_TODOS,
            anulado=False,
            data_hora_inicio__lte=fim_ano,
            data_hora_fim__gte=inicio_ano,
        )
        .select_related("artigo")
        .order_by("data_hora_inicio", "id")
    )

    leave_map = _build_leave_map(licencas_para_cal)
    return _build_year_calendar(ano, feriados_qs, leave_map=leave_map)


def _ferias_contexto(request):
    # ✅ anos: 2019 até ano atual + 10
    ano_atual = timezone.now().year
    lista_anos = list(range(2019, ano_atual + 11))

    agora = timezone.now()

    ano_param = request.GET.get("ano")
    if ano_param not in (None, ""):
        try:
            ano_escolhido = int(ano_param)
        except ValueError:
            ano_escolhido = agora.year
    else:
        ano_escolhido = agora.year

    # --- intervalo do ano escolhido (para apanhar férias que atravessam anos) ---
    inicio_ano = timezone.make_aware(datetime(ano_escolhido, 1, 1, 0, 0, 0))
    fim_ano = timezone.make_aware(datetime(ano_escolhido, 12, 31, 23, 59, 59))

    # Feriados
    feriados_anuais = FeriadosGlobal.objects.all()
    feriados_anuais_ano = FeriadosGlobal.objects.filter(data__year=ano_escolhido)

    # Intervalo de marcação
    intervalo_marcacao = IntrevaloParaMarcarFerias.objects.filter(
        Q(data_hora_inicio__year=ano_escolhido) & Q(data_hora_fim__year=ano_escolhido)
    )

    # User
    pk = request.user.id
    user = get_object_or_404(User, id=pk)

    # Direitos (dias anuais)
    dias_de_ferias = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais.objects.filter(
        user_id=pk, ano=ano_escolhido
    )

    # Códigos por grupo
    C_FAAM = ("FAAM", "FAAC")
    C_FACM = ("FACM", "FACC")
    C_FTSM = ("FTSM", "FTSC")
    C_FOUT = ("FRVM", "ACTM")
    CODIGOS_TODOS = (C_FAAM + C_FACM + C_FTSM + C_FOUT)

    # ✅ Base QS (overlap no ano) — assim tabela também apanha atravessamentos
    base_qs = (
        PessoaVinculadaSituacaoDiariaIndividual.objects
        .filter(
            user_id=pk,
            artigo__codigo_artigo__in=CODIGOS_TODOS,
            data_hora_inicio__lte=fim_ano,
            data_hora_fim__gte=inicio_ano,
        )
        .select_related("artigo")
    )

    # Para stats (não anuladas)
    faam = base_qs.filter(artigo__codigo_artigo__in=C_FAAM, anulado=False)
    facm = base_qs.filter(artigo__codigo_artigo__in=C_FACM, anulado=False)
    ftsm = base_qs.filter(artigo__codigo_artigo__in=C_FTSM, anulado=False)
    fout = base_qs.filter(artigo__codigo_artigo__in=C_FOUT, anulado=False)

    # Gozadas = fim <= agora + verificacao=True
    faam_gozadas = faam.filter(data_hora_fim__lte=agora, verificacao=True)
    facm_gozadas = facm.filter(data_hora_fim__lte=agora, verificacao=True)
    ftsm_gozadas = ftsm.filter(data_hora_fim__lte=agora, verificacao=True)
    fout_gozadas = fout.filter(data_hora_fim__lte=agora, verificacao=True)

    # Todas as licenças para a tabela (inclui anuladas)
    licencas_ferias = base_qs.order_by("data_hora_inicio", "id")

    prazo_aberto = intervalo_marcacao.filter(data_hora_fim__gt=agora).exists()
    is_militar = (user.pessoa_vinculada_identificacao.situacao_geral.situacao_geral == "Militar")

    # URLs em cada licença
    licencas_ferias_list = list(licencas_ferias)
    for l in licencas_ferias_list:
        edit_url, delete_url, print_url = _ferias_urls(l, is_militar=is_militar)
        l.edit_url = edit_url
        l.delete_url = delete_url
        l.print_url = print_url

    # ✅ Leave map para o calendário:
    # - marca férias planeadas (autorizadas OU não), desde que não estejam anuladas
    licencas_para_calendario = base_qs.filter(anulado=False)

    leave_map = _build_leave_map(licencas_para_calendario)

    # ✅ Calendário com leave_map
    calendario_ano = _build_year_calendar(
        ano_escolhido,
        feriados_anuais_ano,
        leave_map=leave_map
    )

    # ✅ Calendário com leave_map
    calendario_ano = _build_year_calendar(ano_escolhido, feriados_anuais_ano, leave_map=leave_map)

    # ------------------------------------------------------------
    # CONTAS NO SERVIDOR
    # ------------------------------------------------------------
    direitos = {"faam_total": 0, "facm_total": 0, "ftsm_total": 0, "fout_total": 0}
    if dias_de_ferias.exists():
        d = dias_de_ferias.first()
        direitos["faam_total"] = int(getattr(d, "dias_ferias_ano_anterior", 0) or 0)
        direitos["facm_total"] = int(getattr(d, "dias_ferias_ano_corrente", 0) or 0)
        direitos["ftsm_total"] = int(getattr(d, "dias_ferias_tempo_servico", 0) or 0)
        direitos["fout_total"] = int(getattr(d, "dias_ferias_outros", 0) or 0)

    faam_planeadas = _sum_dias(faam)
    facm_planeadas = _sum_dias(facm)
    ftsm_planeadas = _sum_dias(ftsm)
    fout_planeadas = _sum_dias(fout)

    faam_goz = _sum_dias(faam_gozadas)
    facm_goz = _sum_dias(facm_gozadas)
    ftsm_goz = _sum_dias(ftsm_gozadas)
    fout_goz = _sum_dias(fout_gozadas)

    stats = {
        "faam": {
            "total": direitos["faam_total"],
            "planeadas": faam_planeadas,
            "gozadas": faam_goz,
            "por_planear": max(direitos["faam_total"] - faam_planeadas, 0),
            "overplanned": (faam_planeadas > direitos["faam_total"]),
        },
        "facm": {
            "total": direitos["facm_total"],
            "planeadas": facm_planeadas,
            "gozadas": facm_goz,
            "por_planear": max(direitos["facm_total"] - facm_planeadas, 0),
            "overplanned": (facm_planeadas > direitos["facm_total"]),
        },
        "ftsm": {
            "total": direitos["ftsm_total"],
            "planeadas": ftsm_planeadas,
            "gozadas": ftsm_goz,
            "por_planear": max(direitos["ftsm_total"] - ftsm_planeadas, 0),
            "overplanned": (ftsm_planeadas > direitos["ftsm_total"]),
        },
        "fout": {
            "total": direitos["fout_total"],
            "planeadas": fout_planeadas,
            "gozadas": fout_goz,
            "por_planear": max(direitos["fout_total"] - fout_planeadas, 0),
            "overplanned": (fout_planeadas > direitos["fout_total"]),
        },
    }

    tem_licencas_anuladas = licencas_ferias.filter(anulado=True).exists()

    context = {
        "lista_anos": lista_anos,
        "feriados_anuais": feriados_anuais,
        "ano_escolhido": ano_escolhido,

        "intervalo_marcacao": intervalo_marcacao,
        "agora": agora,

        "user": user,
        "dias_de_ferias": dias_de_ferias,
        "licencas_ferias": licencas_ferias_list,
        "tem_licencas_anuladas": tem_licencas_anuladas,
        "prazo_aberto": prazo_aberto,

        "faam": faam,
        "faam_gozadas": faam_gozadas,
        "facm": facm,
        "facm_gozadas": facm_gozadas,
        "ftsm": ftsm,
        "ftsm_gozadas": ftsm_gozadas,
        "fout": fout,
        "fout_gozadas": fout_gozadas,

        "calendario_ano": calendario_ano,
        "stats": stats,
    }

    return context


@login_required(login_url="/login/")
def area_individual_gestao_ferias(request):
    return render(request, "gestao/ai/gestao/ferias/index.html", _ferias_contexto(request))


# ============================================================
# MILITARES
# ============================================================

@login_required(login_url="/login/")
def area_individual_gestao_ferias_ano_anterior_adicionar(request):
    ano_atual = timezone.now().year

    feriados_anuais = FeriadosGlobal.objects.all()
    feriados_anuais_ano_atual = FeriadosGlobal.objects.filter(data__year=ano_atual)
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = request.user.id

    user_ccs = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="CCS")
    user_compge = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="CompGE")
    user_btm_ccs = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="BTm/CCS")
    user_btm_ctm = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="BTm/CTm")
    user_btm_ctmap = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="BTm/CTmAp")

    indicacoes_ccs = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="CCS", data_inicio__year=ano_atual)
    indicacoes_compge = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="CompGE", data_inicio__year=ano_atual)
    indicacoes_btm_ccs = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="BTm/CCS", data_inicio__year=ano_atual)
    indicacoes_btm_ctm = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="BTm/CTm", data_inicio__year=ano_atual)
    indicacoes_btm_ctmap = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="BTm/CTmAp", data_inicio__year=ano_atual)

    nr_indicacoes_ccs = indicacoes_ccs.count()
    nr_indicacoes_compge = indicacoes_compge.count()
    nr_indicacoes_btm_ccs = indicacoes_btm_ccs.count()
    nr_indicacoes_btm_ctm = indicacoes_btm_ctm.count()
    nr_indicacoes_btm_ctmap = indicacoes_btm_ctmap.count()

    form = SituacaoDiariaLicencaParaFeriasAnoAnteriorForm(
        request.POST or None,
        request.FILES or None,
        initial={"user": user}
    )

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, "Licença Para Férias adicionada com sucesso!")
        return HttpResponseRedirect(reverse("area_individual_gestao_ferias"))

    calendario_ano = _calendario_com_licencas(user_id=user, ano=ano_atual, feriados_qs=feriados_anuais_ano_atual)

    context = {
        "user": user,
        "user_ccs": user_ccs,
        "user_compge": user_compge,
        "user_btm_ccs": user_btm_ccs,
        "user_btm_ctm": user_btm_ctm,
        "user_btm_ctmap": user_btm_ctmap,

        "indicacoes_ccs": indicacoes_ccs,
        "indicacoes_compge": indicacoes_compge,
        "indicacoes_btm_ccs": indicacoes_btm_ccs,
        "indicacoes_btm_ctm": indicacoes_btm_ctm,
        "indicacoes_btm_ctmap": indicacoes_btm_ctmap,

        "nr_indicacoes_ccs": nr_indicacoes_ccs,
        "nr_indicacoes_compge": nr_indicacoes_compge,
        "nr_indicacoes_btm_ccs": nr_indicacoes_btm_ccs,
        "nr_indicacoes_btm_ctm": nr_indicacoes_btm_ctm,
        "nr_indicacoes_btm_ctmap": nr_indicacoes_btm_ctmap,

        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
        "feriados_anuais_ano_atual": feriados_anuais_ano_atual,

        "calendario_ano": calendario_ano,
    }

    return render(request, "gestao/ai/gestao/ferias/militares/ano_anterior/adicionar.html", context)


# Área Individual - Gestão - Férias - Ano Anterior - Editar
@login_required(login_url="/login/")
def area_individual_gestao_ferias_ano_anterior_editar(request, pk=None):
    ano_atual = timezone.now().year

    feriados_anuais = FeriadosGlobal.objects.all()
    feriados_anuais_ano_atual = FeriadosGlobal.objects.filter(data__year=ano_atual)
    user = request.user.id

    user_ccs = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="CCS")
    user_compge = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="CompGE")
    user_btm_ccs = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="BTm/CCS")
    user_btm_ctm = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="BTm/CTm")
    user_btm_ctmap = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="BTm/CTmAp")

    indicacoes_ccs = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="CCS", data_inicio__year=ano_atual)
    indicacoes_compge = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="CompGE", data_inicio__year=ano_atual)
    indicacoes_btm_ccs = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="BTm/CCS", data_inicio__year=ano_atual)
    indicacoes_btm_ctm = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="BTm/CTm", data_inicio__year=ano_atual)
    indicacoes_btm_ctmap = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="BTm/CTmAp", data_inicio__year=ano_atual)

    nr_indicacoes_ccs = indicacoes_ccs.count()
    nr_indicacoes_compge = indicacoes_compge.count()
    nr_indicacoes_btm_ccs = indicacoes_btm_ccs.count()
    nr_indicacoes_btm_ctm = indicacoes_btm_ctm.count()
    nr_indicacoes_btm_ctmap = indicacoes_btm_ctmap.count()

    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pk)
    form = SituacaoDiariaLicencaParaFeriasAnoAnteriorForm(
        request.POST or None,
        request.FILES or None,
        instance=situacao
    )

    if request.user.id == situacao.user_id and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, "Licença Para Férias editada com sucesso!")
        return HttpResponseRedirect(reverse("area_individual_gestao_ferias"))

    calendario_ano = _calendario_com_licencas(user_id=user, ano=ano_atual, feriados_qs=feriados_anuais_ano_atual)

    context = {
        "user": user,
        "user_ccs": user_ccs,
        "user_compge": user_compge,
        "user_btm_ccs": user_btm_ccs,
        "user_btm_ctm": user_btm_ctm,
        "user_btm_ctmap": user_btm_ctmap,

        "indicacoes_ccs": indicacoes_ccs,
        "indicacoes_compge": indicacoes_compge,
        "indicacoes_btm_ccs": indicacoes_btm_ccs,
        "indicacoes_btm_ctm": indicacoes_btm_ctm,
        "indicacoes_btm_ctmap": indicacoes_btm_ctmap,

        "nr_indicacoes_ccs": nr_indicacoes_ccs,
        "nr_indicacoes_compge": nr_indicacoes_compge,
        "nr_indicacoes_btm_ccs": nr_indicacoes_btm_ccs,
        "nr_indicacoes_btm_ctm": nr_indicacoes_btm_ctm,
        "nr_indicacoes_btm_ctmap": nr_indicacoes_btm_ctmap,

        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
        "feriados_anuais_ano_atual": feriados_anuais_ano_atual,

        "calendario_ano": calendario_ano,
    }

    return render(request, "gestao/ai/gestao/ferias/militares/ano_anterior/editar.html", context)


# Área Individual - Gestão - Férias - Ano Corrente - Adicionar
@login_required(login_url="/login/")
def area_individual_gestao_ferias_ano_corrente_adicionar(request):
    ano_atual = timezone.now().year

    feriados_anuais = FeriadosGlobal.objects.all()
    feriados_anuais_ano_atual = FeriadosGlobal.objects.filter(data__year=ano_atual)
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = request.user.id

    user_ccs = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="CCS")
    user_compge = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="CompGE")
    user_btm_ccs = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="BTm/CCS")
    user_btm_ctm = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="BTm/CTm")
    user_btm_ctmap = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="BTm/CTmAp")

    indicacoes_ccs = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="CCS", data_inicio__year=ano_atual)
    indicacoes_compge = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="CompGE", data_inicio__year=ano_atual)
    indicacoes_btm_ccs = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="BTm/CCS", data_inicio__year=ano_atual)
    indicacoes_btm_ctm = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="BTm/CTm", data_inicio__year=ano_atual)
    indicacoes_btm_ctmap = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="BTm/CTmAp", data_inicio__year=ano_atual)

    nr_indicacoes_ccs = indicacoes_ccs.count()
    nr_indicacoes_compge = indicacoes_compge.count()
    nr_indicacoes_btm_ccs = indicacoes_btm_ccs.count()
    nr_indicacoes_btm_ctm = indicacoes_btm_ctm.count()
    nr_indicacoes_btm_ctmap = indicacoes_btm_ctmap.count()

    form = SituacaoDiariaLicencaParaFeriasAnoCorrenteForm(
        request.POST or None,
        request.FILES or None,
        initial={"user": user}
    )

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, "Licença Para Férias adicionada com sucesso!")
        return HttpResponseRedirect(reverse("area_individual_gestao_ferias"))

    calendario_ano = _calendario_com_licencas(user_id=user, ano=ano_atual, feriados_qs=feriados_anuais_ano_atual)

    context = {
        "user": user,
        "user_ccs": user_ccs,
        "user_compge": user_compge,
        "user_btm_ccs": user_btm_ccs,
        "user_btm_ctm": user_btm_ctm,
        "user_btm_ctmap": user_btm_ctmap,

        "indicacoes_ccs": indicacoes_ccs,
        "indicacoes_compge": indicacoes_compge,
        "indicacoes_btm_ccs": indicacoes_btm_ccs,
        "indicacoes_btm_ctm": indicacoes_btm_ctm,
        "indicacoes_btm_ctmap": indicacoes_btm_ctmap,

        "nr_indicacoes_ccs": nr_indicacoes_ccs,
        "nr_indicacoes_compge": nr_indicacoes_compge,
        "nr_indicacoes_btm_ccs": nr_indicacoes_btm_ccs,
        "nr_indicacoes_btm_ctm": nr_indicacoes_btm_ctm,
        "nr_indicacoes_btm_ctmap": nr_indicacoes_btm_ctmap,

        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
        "feriados_anuais_ano_atual": feriados_anuais_ano_atual,

        "calendario_ano": calendario_ano,
    }

    return render(request, "gestao/ai/gestao/ferias/militares/ano_corrente/adicionar.html", context)


# Área Individual - Gestão - Férias - Ano Corrente - Editar
@login_required(login_url="/login/")
def area_individual_gestao_ferias_ano_corrente_editar(request, pk=None):
    ano_atual = timezone.now().year

    feriados_anuais = FeriadosGlobal.objects.all()
    feriados_anuais_ano_atual = FeriadosGlobal.objects.filter(data__year=ano_atual)
    user = request.user.id

    user_ccs = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="CCS")
    user_compge = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="CompGE")
    user_btm_ccs = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="BTm/CCS")
    user_btm_ctm = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="BTm/CTm")
    user_btm_ctmap = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="BTm/CTmAp")

    indicacoes_ccs = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="CCS", data_inicio__year=ano_atual)
    indicacoes_compge = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="CompGE", data_inicio__year=ano_atual)
    indicacoes_btm_ccs = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="BTm/CCS", data_inicio__year=ano_atual)
    indicacoes_btm_ctm = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="BTm/CTm", data_inicio__year=ano_atual)
    indicacoes_btm_ctmap = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="BTm/CTmAp", data_inicio__year=ano_atual)

    nr_indicacoes_ccs = indicacoes_ccs.count()
    nr_indicacoes_compge = indicacoes_compge.count()
    nr_indicacoes_btm_ccs = indicacoes_btm_ccs.count()
    nr_indicacoes_btm_ctm = indicacoes_btm_ctm.count()
    nr_indicacoes_btm_ctmap = indicacoes_btm_ctmap.count()

    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pk)
    form = SituacaoDiariaLicencaParaFeriasAnoCorrenteForm(
        request.POST or None,
        request.FILES or None,
        instance=situacao
    )

    if request.user.id == situacao.user_id and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, "Licença Para Férias editada com sucesso!")
        return HttpResponseRedirect(reverse("area_individual_gestao_ferias"))

    calendario_ano = _calendario_com_licencas(user_id=user, ano=ano_atual, feriados_qs=feriados_anuais_ano_atual)

    context = {
        "user": user,
        "user_ccs": user_ccs,
        "user_compge": user_compge,
        "user_btm_ccs": user_btm_ccs,
        "user_btm_ctm": user_btm_ctm,
        "user_btm_ctmap": user_btm_ctmap,

        "indicacoes_ccs": indicacoes_ccs,
        "indicacoes_compge": indicacoes_compge,
        "indicacoes_btm_ccs": indicacoes_btm_ccs,
        "indicacoes_btm_ctm": indicacoes_btm_ctm,
        "indicacoes_btm_ctmap": indicacoes_btm_ctmap,

        "nr_indicacoes_ccs": nr_indicacoes_ccs,
        "nr_indicacoes_compge": nr_indicacoes_compge,
        "nr_indicacoes_btm_ccs": nr_indicacoes_btm_ccs,
        "nr_indicacoes_btm_ctm": nr_indicacoes_btm_ctm,
        "nr_indicacoes_btm_ctmap": nr_indicacoes_btm_ctmap,

        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
        "feriados_anuais_ano_atual": feriados_anuais_ano_atual,

        "calendario_ano": calendario_ano,
    }

    return render(request, "gestao/ai/gestao/ferias/militares/ano_corrente/editar.html", context)


# Área Individual - Gestão - Férias - Tempo Serviço - Adicionar
@login_required(login_url="/login/")
def area_individual_gestao_ferias_tempo_servico_adicionar(request):
    ano_atual = timezone.now().year

    feriados_anuais = FeriadosGlobal.objects.all()
    feriados_anuais_ano_atual = FeriadosGlobal.objects.filter(data__year=ano_atual)
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = request.user.id

    user_ccs = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="CCS")
    user_compge = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="CompGE")
    user_btm_ccs = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="BTm/CCS")
    user_btm_ctm = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="BTm/CTm")
    user_btm_ctmap = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="BTm/CTmAp")

    indicacoes_ccs = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="CCS", data_inicio__year=ano_atual)
    indicacoes_compge = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="CompGE", data_inicio__year=ano_atual)
    indicacoes_btm_ccs = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="BTm/CCS", data_inicio__year=ano_atual)
    indicacoes_btm_ctm = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="BTm/CTm", data_inicio__year=ano_atual)
    indicacoes_btm_ctmap = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="BTm/CTmAp", data_inicio__year=ano_atual)

    nr_indicacoes_ccs = indicacoes_ccs.count()
    nr_indicacoes_compge = indicacoes_compge.count()
    nr_indicacoes_btm_ccs = indicacoes_btm_ccs.count()
    nr_indicacoes_btm_ctm = indicacoes_btm_ctm.count()
    nr_indicacoes_btm_ctmap = indicacoes_btm_ctmap.count()

    form = SituacaoDiariaLicencaParaFeriasTempoDeServicoForm(
        request.POST or None,
        request.FILES or None,
        initial={"user": user}
    )

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, "Licença Para Férias adicionada com sucesso!")
        return HttpResponseRedirect(reverse("area_individual_gestao_ferias"))

    calendario_ano = _calendario_com_licencas(user_id=user, ano=ano_atual, feriados_qs=feriados_anuais_ano_atual)

    context = {
        "user": user,
        "user_ccs": user_ccs,
        "user_compge": user_compge,
        "user_btm_ccs": user_btm_ccs,
        "user_btm_ctm": user_btm_ctm,
        "user_btm_ctmap": user_btm_ctmap,

        "indicacoes_ccs": indicacoes_ccs,
        "indicacoes_compge": indicacoes_compge,
        "indicacoes_btm_ccs": indicacoes_btm_ccs,
        "indicacoes_btm_ctm": indicacoes_btm_ctm,
        "indicacoes_btm_ctmap": indicacoes_btm_ctmap,

        "nr_indicacoes_ccs": nr_indicacoes_ccs,
        "nr_indicacoes_compge": nr_indicacoes_compge,
        "nr_indicacoes_btm_ccs": nr_indicacoes_btm_ccs,
        "nr_indicacoes_btm_ctm": nr_indicacoes_btm_ctm,
        "nr_indicacoes_btm_ctmap": nr_indicacoes_btm_ctmap,

        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
        "feriados_anuais_ano_atual": feriados_anuais_ano_atual,

        "calendario_ano": calendario_ano,
    }

    return render(request, "gestao/ai/gestao/ferias/militares/tempo_servico/adicionar.html", context)


# Área Individual - Gestão - Férias - Tempo Serviço - Editar
@login_required(login_url="/login/")
def area_individual_gestao_ferias_tempo_servico_editar(request, pk=None):
    ano_atual = timezone.now().year

    feriados_anuais = FeriadosGlobal.objects.all()
    feriados_anuais_ano_atual = FeriadosGlobal.objects.filter(data__year=ano_atual)
    user = request.user.id

    user_ccs = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="CCS")
    user_compge = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="CompGE")
    user_btm_ccs = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="BTm/CCS")
    user_btm_ctm = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="BTm/CTm")
    user_btm_ctmap = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="BTm/CTmAp")

    indicacoes_ccs = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="CCS", data_inicio__year=ano_atual)
    indicacoes_compge = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="CompGE", data_inicio__year=ano_atual)
    indicacoes_btm_ccs = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="BTm/CCS", data_inicio__year=ano_atual)
    indicacoes_btm_ctm = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="BTm/CTm", data_inicio__year=ano_atual)
    indicacoes_btm_ctmap = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="BTm/CTmAp", data_inicio__year=ano_atual)

    nr_indicacoes_ccs = indicacoes_ccs.count()
    nr_indicacoes_compge = indicacoes_compge.count()
    nr_indicacoes_btm_ccs = indicacoes_btm_ccs.count()
    nr_indicacoes_btm_ctm = indicacoes_btm_ctm.count()
    nr_indicacoes_btm_ctmap = indicacoes_btm_ctmap.count()

    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pk)
    form = SituacaoDiariaLicencaParaFeriasTempoDeServicoForm(
        request.POST or None,
        request.FILES or None,
        instance=situacao
    )

    if request.user.id == situacao.user_id and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, "Licença Para Férias editada com sucesso!")
        return HttpResponseRedirect(reverse("area_individual_gestao_ferias"))

    calendario_ano = _calendario_com_licencas(user_id=user, ano=ano_atual, feriados_qs=feriados_anuais_ano_atual)

    context = {
        "user": user,
        "user_ccs": user_ccs,
        "user_compge": user_compge,
        "user_btm_ccs": user_btm_ccs,
        "user_btm_ctm": user_btm_ctm,
        "user_btm_ctmap": user_btm_ctmap,

        "indicacoes_ccs": indicacoes_ccs,
        "indicacoes_compge": indicacoes_compge,
        "indicacoes_btm_ccs": indicacoes_btm_ccs,
        "indicacoes_btm_ctm": indicacoes_btm_ctm,
        "indicacoes_btm_ctmap": indicacoes_btm_ctmap,

        "nr_indicacoes_ccs": nr_indicacoes_ccs,
        "nr_indicacoes_compge": nr_indicacoes_compge,
        "nr_indicacoes_btm_ccs": nr_indicacoes_btm_ccs,
        "nr_indicacoes_btm_ctm": nr_indicacoes_btm_ctm,
        "nr_indicacoes_btm_ctmap": nr_indicacoes_btm_ctmap,

        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
        "feriados_anuais_ano_atual": feriados_anuais_ano_atual,

        "calendario_ano": calendario_ano,
    }

    return render(request, "gestao/ai/gestao/ferias/militares/tempo_servico/editar.html", context)


# Área Individual - Gestão - Férias - Outros - Adicionar
@login_required(login_url="/login/")
def area_individual_gestao_ferias_outros_adicionar(request):
    ano_atual = timezone.now().year

    feriados_anuais = FeriadosGlobal.objects.all()
    feriados_anuais_ano_atual = FeriadosGlobal.objects.filter(data__year=ano_atual)
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = request.user.id

    user_ccs = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="CCS")
    user_compge = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="CompGE")
    user_btm_ccs = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="BTm/CCS")
    user_btm_ctm = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="BTm/CTm")
    user_btm_ctmap = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="BTm/CTmAp")

    indicacoes_ccs = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="CCS", data_inicio__year=ano_atual)
    indicacoes_compge = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="CompGE", data_inicio__year=ano_atual)
    indicacoes_btm_ccs = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="BTm/CCS", data_inicio__year=ano_atual)
    indicacoes_btm_ctm = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="BTm/CTm", data_inicio__year=ano_atual)
    indicacoes_btm_ctmap = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="BTm/CTmAp", data_inicio__year=ano_atual)

    nr_indicacoes_ccs = indicacoes_ccs.count()
    nr_indicacoes_compge = indicacoes_compge.count()
    nr_indicacoes_btm_ccs = indicacoes_btm_ccs.count()
    nr_indicacoes_btm_ctm = indicacoes_btm_ctm.count()
    nr_indicacoes_btm_ctmap = indicacoes_btm_ctmap.count()

    form = SituacaoDiariaLicencaParaFeriasOutrosForm(
        request.POST or None,
        request.FILES or None,
        initial={"user": user}
    )

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, "Licença Para Férias adicionada com sucesso!")
        return HttpResponseRedirect(reverse("area_individual_gestao_ferias"))

    calendario_ano = _calendario_com_licencas(user_id=user, ano=ano_atual, feriados_qs=feriados_anuais_ano_atual)

    context = {
        "user": user,
        "user_ccs": user_ccs,
        "user_compge": user_compge,
        "user_btm_ccs": user_btm_ccs,
        "user_btm_ctm": user_btm_ctm,
        "user_btm_ctmap": user_btm_ctmap,

        "indicacoes_ccs": indicacoes_ccs,
        "indicacoes_compge": indicacoes_compge,
        "indicacoes_btm_ccs": indicacoes_btm_ccs,
        "indicacoes_btm_ctm": indicacoes_btm_ctm,
        "indicacoes_btm_ctmap": indicacoes_btm_ctmap,

        "nr_indicacoes_ccs": nr_indicacoes_ccs,
        "nr_indicacoes_compge": nr_indicacoes_compge,
        "nr_indicacoes_btm_ccs": nr_indicacoes_btm_ccs,
        "nr_indicacoes_btm_ctm": nr_indicacoes_btm_ctm,
        "nr_indicacoes_btm_ctmap": nr_indicacoes_btm_ctmap,

        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
        "feriados_anuais_ano_atual": feriados_anuais_ano_atual,

        "calendario_ano": calendario_ano,
    }

    return render(request, "gestao/ai/gestao/ferias/militares/outros/adicionar.html", context)


# Área Individual - Gestão - Férias - Outros - Editar
@login_required(login_url="/login/")
def area_individual_gestao_ferias_outros_editar(request, pk=None):
    ano_atual = timezone.now().year

    feriados_anuais = FeriadosGlobal.objects.all()
    feriados_anuais_ano_atual = FeriadosGlobal.objects.filter(data__year=ano_atual)
    user = request.user.id

    user_ccs = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="CCS")
    user_compge = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="CompGE")
    user_btm_ccs = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="BTm/CCS")
    user_btm_ctm = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="BTm/CTm")
    user_btm_ctmap = PessoaVinculadaColocacaoGeral.objects.filter(user_id=user, subunidade__abreviatura="BTm/CTmAp")

    indicacoes_ccs = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="CCS", data_inicio__year=ano_atual)
    indicacoes_compge = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="CompGE", data_inicio__year=ano_atual)
    indicacoes_btm_ccs = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="BTm/CCS", data_inicio__year=ano_atual)
    indicacoes_btm_ctm = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="BTm/CTm", data_inicio__year=ano_atual)
    indicacoes_btm_ctmap = IndicacoesParaMarcarFerias.objects.filter(subunidade__abreviatura="BTm/CTmAp", data_inicio__year=ano_atual)

    nr_indicacoes_ccs = indicacoes_ccs.count()
    nr_indicacoes_compge = indicacoes_compge.count()
    nr_indicacoes_btm_ccs = indicacoes_btm_ccs.count()
    nr_indicacoes_btm_ctm = indicacoes_btm_ctm.count()
    nr_indicacoes_btm_ctmap = indicacoes_btm_ctmap.count()

    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pk)
    form = SituacaoDiariaLicencaParaFeriasOutrosForm(
        request.POST or None,
        request.FILES or None,
        instance=situacao
    )

    if request.user.id == situacao.user_id and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, "Licença Para Férias editada com sucesso!")
        return HttpResponseRedirect(reverse("area_individual_gestao_ferias"))

    calendario_ano = _calendario_com_licencas(user_id=user, ano=ano_atual, feriados_qs=feriados_anuais_ano_atual)

    context = {
        "user": user,
        "user_ccs": user_ccs,
        "user_compge": user_compge,
        "user_btm_ccs": user_btm_ccs,
        "user_btm_ctm": user_btm_ctm,
        "user_btm_ctmap": user_btm_ctmap,

        "indicacoes_ccs": indicacoes_ccs,
        "indicacoes_compge": indicacoes_compge,
        "indicacoes_btm_ccs": indicacoes_btm_ccs,
        "indicacoes_btm_ctm": indicacoes_btm_ctm,
        "indicacoes_btm_ctmap": indicacoes_btm_ctmap,

        "nr_indicacoes_ccs": nr_indicacoes_ccs,
        "nr_indicacoes_compge": nr_indicacoes_compge,
        "nr_indicacoes_btm_ccs": nr_indicacoes_btm_ccs,
        "nr_indicacoes_btm_ctm": nr_indicacoes_btm_ctm,
        "nr_indicacoes_btm_ctmap": nr_indicacoes_btm_ctmap,

        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
        "feriados_anuais_ano_atual": feriados_anuais_ano_atual,

        "calendario_ano": calendario_ano,
    }

    return render(request, "gestao/ai/gestao/ferias/militares/outros/editar.html", context)


# ============================================================
# CIVIS
# ============================================================

@login_required(login_url="/login/")
def area_individual_gestao_ferias_ano_anterior_civis_adicionar(request):
    ano_atual = timezone.now().year

    feriados_anuais = FeriadosGlobal.objects.all()
    feriados_anuais_ano_atual = FeriadosGlobal.objects.filter(data__year=ano_atual)
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = request.user.id

    form = SituacaoDiariaLicencaParaFeriasAnoAnteriorCivisForm(
        request.POST or None,
        request.FILES or None,
        initial={"user": user}
    )

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, "Licença Para Férias adicionada com sucesso!")
        return HttpResponseRedirect(reverse("area_individual_gestao_ferias"))

    calendario_ano = _calendario_com_licencas(user_id=user, ano=ano_atual, feriados_qs=feriados_anuais_ano_atual)

    context = {
        "user": user,
        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
        "feriados_anuais_ano_atual": feriados_anuais_ano_atual,
        "calendario_ano": calendario_ano,
    }

    return render(request, "gestao/ai/gestao/ferias/civis/ano_anterior/adicionar.html", context)


@login_required(login_url="/login/")
def area_individual_gestao_ferias_ano_anterior_civis_editar(request, pk=None):
    ano_atual = timezone.now().year

    feriados_anuais = FeriadosGlobal.objects.all()
    feriados_anuais_ano_atual = FeriadosGlobal.objects.filter(data__year=ano_atual)
    user = request.user.id

    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pk)
    form = SituacaoDiariaLicencaParaFeriasAnoAnteriorCivisForm(
        request.POST or None,
        request.FILES or None,
        instance=situacao
    )

    if request.user.id == situacao.user_id and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, "Licença Para Férias editada com sucesso!")
        return HttpResponseRedirect(reverse("area_individual_gestao_ferias"))

    calendario_ano = _calendario_com_licencas(user_id=user, ano=ano_atual, feriados_qs=feriados_anuais_ano_atual)

    context = {
        "user": user,
        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
        "feriados_anuais_ano_atual": feriados_anuais_ano_atual,
        "calendario_ano": calendario_ano,
    }

    return render(request, "gestao/ai/gestao/ferias/civis/ano_anterior/editar.html", context)


@login_required(login_url="/login/")
def area_individual_gestao_ferias_ano_corrente_civis_adicionar(request):
    ano_atual = timezone.now().year

    feriados_anuais = FeriadosGlobal.objects.all()
    feriados_anuais_ano_atual = FeriadosGlobal.objects.filter(data__year=ano_atual)
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = request.user.id

    form = SituacaoDiariaLicencaParaFeriasAnoCorrenteCivisForm(
        request.POST or None,
        request.FILES or None,
        initial={"user": user}
    )

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, "Licença Para Férias adicionada com sucesso!")
        return HttpResponseRedirect(reverse("area_individual_gestao_ferias"))

    calendario_ano = _calendario_com_licencas(user_id=user, ano=ano_atual, feriados_qs=feriados_anuais_ano_atual)

    context = {
        "user": user,
        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
        "feriados_anuais_ano_atual": feriados_anuais_ano_atual,
        "calendario_ano": calendario_ano,
    }

    return render(request, "gestao/ai/gestao/ferias/civis/ano_corrente/adicionar.html", context)


@login_required(login_url="/login/")
def area_individual_gestao_ferias_ano_corrente_civis_editar(request, pk=None):
    ano_atual = timezone.now().year

    feriados_anuais = FeriadosGlobal.objects.all()
    feriados_anuais_ano_atual = FeriadosGlobal.objects.filter(data__year=ano_atual)
    user = request.user.id

    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pk)
    form = SituacaoDiariaLicencaParaFeriasAnoCorrenteCivisForm(
        request.POST or None,
        request.FILES or None,
        instance=situacao
    )

    if request.user.id == situacao.user_id and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, "Licença Para Férias editada com sucesso!")
        return HttpResponseRedirect(reverse("area_individual_gestao_ferias"))

    calendario_ano = _calendario_com_licencas(user_id=user, ano=ano_atual, feriados_qs=feriados_anuais_ano_atual)

    context = {
        "user": user,
        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
        "feriados_anuais_ano_atual": feriados_anuais_ano_atual,
        "calendario_ano": calendario_ano,
    }

    return render(request, "gestao/ai/gestao/ferias/civis/ano_corrente/editar.html", context)


@login_required(login_url="/login/")
def area_individual_gestao_ferias_tempo_servico_civis_adicionar(request):
    ano_atual = timezone.now().year

    feriados_anuais = FeriadosGlobal.objects.all()
    feriados_anuais_ano_atual = FeriadosGlobal.objects.filter(data__year=ano_atual)
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = request.user.id

    form = SituacaoDiariaLicencaParaFeriasTempoDeServicoCivisForm(
        request.POST or None,
        request.FILES or None,
        initial={"user": user}
    )

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, "Licença Para Férias adicionada com sucesso!")
        return HttpResponseRedirect(reverse("area_individual_gestao_ferias"))

    calendario_ano = _calendario_com_licencas(user_id=user, ano=ano_atual, feriados_qs=feriados_anuais_ano_atual)

    context = {
        "user": user,
        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
        "feriados_anuais_ano_atual": feriados_anuais_ano_atual,
        "calendario_ano": calendario_ano,
    }

    return render(request, "gestao/ai/gestao/ferias/civis/tempo_servico/adicionar.html", context)


@login_required(login_url="/login/")
def area_individual_gestao_ferias_tempo_servico_civis_editar(request, pk=None):
    ano_atual = timezone.now().year

    feriados_anuais = FeriadosGlobal.objects.all()
    feriados_anuais_ano_atual = FeriadosGlobal.objects.filter(data__year=ano_atual)
    user = request.user.id

    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pk)
    form = SituacaoDiariaLicencaParaFeriasTempoDeServicoCivisForm(
        request.POST or None,
        request.FILES or None,
        instance=situacao
    )

    if request.user.id == situacao.user_id and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, "Licença Para Férias editada com sucesso!")
        return HttpResponseRedirect(reverse("area_individual_gestao_ferias"))

    calendario_ano = _calendario_com_licencas(user_id=user, ano=ano_atual, feriados_qs=feriados_anuais_ano_atual)

    context = {
        "user": user,
        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
        "feriados_anuais_ano_atual": feriados_anuais_ano_atual,
        "calendario_ano": calendario_ano,
    }

    return render(request, "gestao/ai/gestao/ferias/civis/tempo_servico/editar.html", context)


# Área Individual - Gestão - Mérito/Dispensa - Lista
@login_required(login_url="/login/")
def area_individual_gestao_merito_dispensa_individual(request):
    pk = request.user.id
    user = get_object_or_404(User, id=pk)
    dias_merito_dispensa = PessoaVinculadaGestaoDiasMerito.objects.filter(Q(user_id=pk) & Q(fechado=False))

    situacao_diaria_dias_merito_dispensa = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user_id=pk) & (Q(artigo__codigo_artigo="LMER") | Q(artigo__codigo_artigo="DISP")))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=dias_merito_dispensa)

    context = {
        'user': user,
        'dias_merito_dispensa': dias_merito_dispensa,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'situacao_diaria_dias_merito_dispensa': situacao_diaria_dias_merito_dispensa,
    }

    return render(request, 'gestao/ai/gestao/dias_merito_dispensa/lista.html',
                  context)


# Área Individual - Gestão - Mérito/Dispensa - Lista Global
@login_required(login_url="/login/")
def area_individual_gestao_merito_dispensa_individual_global(request):
    pk = request.user.id
    user = get_object_or_404(User, id=pk)
    dias_merito_dispensa = PessoaVinculadaGestaoDiasMerito.objects.filter(Q(user_id=pk))

    situacao_diaria_dias_merito_dispensa = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user_id=pk) & (Q(artigo__codigo_artigo="LMER") | Q(artigo__codigo_artigo="DISP")))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=dias_merito_dispensa)

    context = {
        'user': user,
        'dias_merito_dispensa': dias_merito_dispensa,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'situacao_diaria_dias_merito_dispensa': situacao_diaria_dias_merito_dispensa,
    }

    return render(request,
                  'gestao/ai/gestao/dias_merito_dispensa/lista_global.html',
                  context)


# Área Individual - Gestão - Mérito - Verificação
@login_required(login_url="/login/")
def area_individual_gestao_merito_individual_verificacao(request, pkk=None):
    pk = request.user.id
    user = get_object_or_404(User, id=pk)
    merito = get_object_or_404(PessoaVinculadaGestaoDiasMerito, id=pkk)
    context = {
        "user": user,
        **dados_verificacao_licenca(merito, pk, "merito"),
    }

    return render(request,
                  'gestao/ai/gestao/dias_merito_dispensa/_verificacao.html',
                  context)


# Área Individual - Gestão - Mérito FND - Verificação
@login_required(login_url="/login/")
def area_individual_gestao_merito_fnd_individual_verificacao(request, pkk=None):
    pk = request.user.id
    user = get_object_or_404(User, id=pk)
    merito = get_object_or_404(PessoaVinculadaGestaoDiasMerito, id=pkk)
    context = {
        "user": user,
        **dados_verificacao_licenca(merito, pk, "merito_fnd"),
    }

    return render(request,
                  'gestao/ai/gestao/dias_merito_dispensa/_verificacao.html',
                  context)


# Área Individual - Gestão - Dispensa - Verificação
@login_required(login_url="/login/")
def area_individual_gestao_dispensa_individual_verificacao(request, pkk=None):
    pk = request.user.id
    user = get_object_or_404(User, id=pk)
    dispensa = get_object_or_404(PessoaVinculadaGestaoDiasMerito, id=pkk)
    context = {
        "user": user,
        **dados_verificacao_licenca(dispensa, pk, "dispensa"),
    }

    return render(request,
                  'gestao/ai/gestao/dias_merito_dispensa/_verificacao.html',
                  context)


# Situações Diárias - Licenças - Passaporte - Imprimir
@login_required(login_url="/login/")
def area_individual_licenca_ferias_passaporte(request, pkk=None):
    pk = request.user.id
    user = get_object_or_404(User, id=pk)
    if PessoaVinculadaSituacaoDiariaIndividual.objects.filter(id=pkk, user_id=pk, anulado=True).exists():
        messages.error(request, 'Esta licença está anulada: o passaporte não pode ser impresso.')
        return HttpResponseRedirect(reverse("area_individual_gestao_ferias"))

    hoje = timezone.now()

    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user_id=pk)
        &
        Q(id=pkk)
        &
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user_id=pk)
        &
        Q(id=pkk)
        &
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user_id=pk)
        &
        Q(id=pkk)
        &
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
    )

    dados = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk, user_id=pk)

    context = {
        "hoje": hoje,

        "user": user,
        "dados": dados,

        'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
        'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
        'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
    }

    return render(request, 'gestao/ai/gestao/ferias/passaporte/licenca.html', context)


# Área Individual - Gestão - Guias de Marcha - Lista
@login_required(login_url="/login/")
def area_individual_gestao_guias_marcha(request):
    pk = request.user.id
    user = get_object_or_404(User, id=pk)
    nim = user.username
    guias_marcha = GuiasMarcha.objects.filter(Q(individual__contains=nim) & Q(individual_pedido__isnull=False))

    guias_vap_info = []
    for guia in guias_marcha:
        vap = GuiasMarchaPedidoVAP.objects.filter(guia_marcha=guia).first()
        guias_vap_info.append({
            'guia': guia,
            'vap': vap
        })

    context = {
        "user": user,
        "guias_vap_info": guias_vap_info,
    }

    return render(request, 'gestao/ai/gestao/guias_marcha/lista.html', context)


# Área Individual - Gestão - Guias de Marcha - Imprimir
@login_required(login_url="/login/")
def area_individual_gestao_guias_marcha_imprimir(request, pkk=None):
    pk = request.user.id
    user = get_object_or_404(User, id=pk)
    guia_marcha = get_object_or_404(GuiasMarcha, id=pkk)

    context = {
        "user": user,
        "guia_marcha": guia_marcha,
    }

    return render(request, 'gestao/ai/gestao/guias_marcha/guia_marcha.html', context)


# Área Individual - Gestão - Guias de Marcha - Adicionar Pedido de VAP
@login_required(login_url="/login/")
def area_individual_gestao_guias_marcha_vap_adicionar(request, pkk=None):
    pk = request.user.id
    user = get_object_or_404(User, id=pk)
    guia_marcha = get_object_or_404(GuiasMarcha, id=pkk)

    form = GuiasMarchaPedidoVAPForm(request.POST or None, request.FILES or None, initial={'guia_marcha': pkk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Pedido de VAP adicionado com sucesso!')
        return HttpResponseRedirect(reverse("area_individual_gestao_guias_marcha"))

    context = {
        "user": user,
        "form": form,
        "guia_marcha": guia_marcha,
    }

    return render(request, 'gestao/ai/gestao/guias_marcha/vap/adicionar.html', context)


# Área Individual - Gestão - Guias de Marcha - Editar Pedido de VAP
@login_required(login_url="/login/")
def area_individual_gestao_guias_marcha_vap_editar(request, pkk=None):
    pk = request.user.id
    user = get_object_or_404(User, id=pk)
    vap = get_object_or_404(GuiasMarchaPedidoVAP, id=pkk)

    valor_km = ValorKmVAP.objects.all()
    quantidade_transportados = vap.contar_transportados()

    form = GuiasMarchaPedidoVAPForm(request.POST or None, request.FILES or None, instance=vap)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Pedido de VAP editado com sucesso!')
        return HttpResponseRedirect(reverse("area_individual_gestao_guias_marcha_vap_editar", kwargs={'pkk': pkk}))

    context = {
        "user": user,
        "form": form,
        "vap": vap,
        "valor_km": valor_km,
        "quantidade_transportados": quantidade_transportados,
    }

    return render(request, 'gestao/ai/gestao/guias_marcha/vap/editar.html', context)


@login_required(login_url="/login/")
def area_individual_gestao_guias_marcha_vap_apagar(request, pkk=None):
    pk = request.user.id
    user = get_object_or_404(User, id=pk)
    vap = get_object_or_404(GuiasMarchaPedidoVAP, id=pkk).delete()
    context = {
        'vap': vap,
        'user': user,
    }
    return HttpResponseRedirect(reverse("area_individual_gestao_guias_marcha"))


# Área Individual - Gestão - Guias de Marcha - Imprimir Pedido de VAP
@login_required(login_url="/login/")
def area_individual_gestao_guias_marcha_vap_imprimir(request, pkk=None):
    pk = request.user.id
    user = get_object_or_404(User, id=pk)
    vap = get_object_or_404(GuiasMarchaPedidoVAP, id=pkk)

    valor_km = ValorKmVAP.objects.all()
    quantidade_transportados = vap.contar_transportados()

    context = {
        "user": user,
        "vap": vap,
        "valor_km": valor_km,
        "quantidade_transportados": quantidade_transportados,
    }

    return render(request, 'gestao/ai/gestao/guias_marcha/vap/imprimir.html', context)


# Área Individual - Gestão - Guias de Marcha - Imprimir Pedido de VAP
@login_required(login_url="/login/")
def area_individual_gestao_guias_marcha_vap_autorizacao_proprietario(request, pkk=None):
    pk = request.user.id
    user = get_object_or_404(User, id=pk)
    guias_marcha = get_object_or_404(GuiasMarcha, id=pkk)

    context = {
        "user": user,
        "guias_marcha": guias_marcha,
    }

    return render(request, 'gestao/ai/gestao/guias_marcha/vap/autorizacao_proprietario.html', context)


@login_required(login_url="/login/")
def area_individual_gestao_pedidos_autorizacao(request):
    agora = timezone.now()
    mostrar_todos = request.GET.get('todos') == '1'
    meus = PessoaVinculadaPedidosAutorizacao.objects.filter(
        quem_pede_autorizacao=request.user
    ).select_related('tipo', 'quem_autoriza', 'quem_autoriza__pessoa_vinculada',
                     'decidido_por', 'decidido_por__pessoa_vinculada')
    if not mostrar_todos:
        meus = meus.filter(data_hora_fim__gte=agora)

    para_aprovacao = PessoaVinculadaPedidosAutorizacao.objects.filter(
        quem_autoriza=request.user
    ).select_related('tipo', 'quem_pede_autorizacao', 'quem_pede_autorizacao__pessoa_vinculada',
                     'decidido_por', 'decidido_por__pessoa_vinculada')
    if not mostrar_todos:
        para_aprovacao = para_aprovacao.filter(data_hora_fim__gte=agora)

    total_para_aprovacao = PessoaVinculadaPedidosAutorizacao.objects.filter(
        quem_autoriza=request.user
    ).count()
    pendentes_aprovacao = PessoaVinculadaPedidosAutorizacao.objects.filter(
        quem_autoriza=request.user,
        estado=PessoaVinculadaPedidosAutorizacao.ESTADO_PENDENTE,
    ).count()
    context = {
        'meus_pedidos': meus,
        'total_meus_pedidos': meus.count(),
        'pedidos_para_aprovacao': para_aprovacao,
        'total_pedidos_para_aprovacao_visiveis': para_aprovacao.count(),
        'mostrar_todos': mostrar_todos,
        'tem_pedidos_para_aprovacao': total_para_aprovacao > 0,
        'pendentes_aprovacao': pendentes_aprovacao,
        'agora': agora,
    }
    return render(request, 'gestao/ai/gestao/pedidos_autorizacao/index.html', context)


def _pedido_form_json(request, pedido=None):
    form = PessoaVinculadaPedidoAutorizacaoForm(
        request.POST or None, instance=pedido, utilizador=request.user)
    if request.method == 'POST' and form.is_valid():
        objeto = form.save(commit=False)
        objeto.quem_pede_autorizacao = request.user
        if pedido is None:
            objeto.criado_por = request.user
        objeto.save()
        return JsonResponse({'success': True})
    html = render(request, 'gestao/ai/gestao/pedidos_autorizacao/_form.html', {
        'form': form,
        'pedido': pedido,
    }).content.decode('utf-8')
    return JsonResponse({
        'success': request.method == 'GET',
        'html': html,
    })


@login_required(login_url='/login/')
def area_individual_pedido_autorizacao_adicionar(request):
    return _pedido_form_json(request)


@login_required(login_url='/login/')
def area_individual_pedido_autorizacao_editar(request, pk):
    pedido = get_object_or_404(PessoaVinculadaPedidosAutorizacao, pk=pk,
                               quem_pede_autorizacao=request.user)
    if not pedido.pode_ser_alterado:
        return JsonResponse({'success': False, 'error': 'Este pedido já foi decidido e não pode ser alterado.'}, status=403)
    return _pedido_form_json(request, pedido)


@login_required(login_url='/login/')
def area_individual_pedido_autorizacao_apagar(request, pk):
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Método inválido.'}, status=405)
    pedido = get_object_or_404(PessoaVinculadaPedidosAutorizacao, pk=pk,
                               quem_pede_autorizacao=request.user)
    if not pedido.pode_ser_alterado:
        return JsonResponse({'success': False, 'error': 'Este pedido já foi decidido e não pode ser eliminado.'}, status=403)
    pedido.delete()
    return JsonResponse({'success': True})


@login_required(login_url='/login/')
def area_individual_pedido_autorizacao_decidir(request, pk):
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Método inválido.'}, status=405)
    decisao = request.POST.get('decisao')
    if decisao not in ('aprovado', 'recusado', 'pendente'):
        return JsonResponse({'success': False, 'error': 'Decisão inválida.'}, status=400)
    observacoes = request.POST.get('observacoes', '').strip()
    if decisao == 'recusado' and not observacoes:
        return JsonResponse({'success': False, 'error': 'As observações são obrigatórias quando o pedido não é aprovado.'}, status=400)
    with transaction.atomic():
        pedido = get_object_or_404(
            PessoaVinculadaPedidosAutorizacao.objects.select_for_update(),
            pk=pk, quem_autoriza=request.user,
        )
        pedido.estado = decisao
        pedido.decidido_por = request.user if decisao != 'pendente' else None
        pedido.decidido_em = timezone.now() if decisao != 'pendente' else None
        pedido.observacoes_decisao = (observacoes or None) if decisao != 'pendente' else None
        pedido.save(
            alteracao_decisao=True,
            update_fields=('estado', 'decidido_por', 'decidido_em', 'observacoes_decisao'),
        )
    return JsonResponse({'success': True})


# Área Individual - Gestão - Férias - Apagar (modal; todos os tipos de férias)
@login_required(login_url="/login/")
def area_individual_gestao_ferias_apagar(request, pk=None):
    from django.http import JsonResponse, HttpResponseForbidden
    from django.template.loader import render_to_string
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pk)
    if situacao.user_id != request.user.id:
        return HttpResponseForbidden()
    if request.method == 'POST':
        if not situacao.anulado:
            situacao.delete()
            messages.success(request, 'Licença Para Férias apagada com sucesso!')
        return JsonResponse({'success': True})
    inicio = f'{situacao.data_hora_inicio:%d/%m/%Y}' if situacao.data_hora_inicio else ''
    fim = f'{situacao.data_hora_fim:%d/%m/%Y}' if situacao.data_hora_fim else ''
    html = render_to_string('gestao/em/seclog/modals/_apagar.html', {
        'titulo': 'Apagar férias',
        'pergunta': f'Tem a certeza que pretende apagar o talão n.º {situacao.id} ({situacao.artigo.tipo if situacao.artigo_id else "férias"}, {inicio} a {fim})?',
        'bloquear': situacao.anulado,
        'aviso': 'Esta licença está anulada e não pode ser apagada.' if situacao.anulado else '',
        'action_url': reverse('area_individual_gestao_ferias_apagar', kwargs={'pk': pk}),
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


# ============================================================
# FÉRIAS 2 (teste): marcação de férias de militares no calendário
# ============================================================
# Tipos de férias de militares, pela ordem de apresentação: (chave das stats, código do artigo, nome)
FERIAS2_TIPOS = (
    ("faam", "FAAM", "Férias do ano anterior"),
    ("ftsm", "FTSM", "Férias do tempo de serviço"),
    ("facm", "FACM", "Férias do ano corrente"),
    ("fout", "ACTM", "Férias tipo outras"),
)
FERIAS2_UTILIZADORES = ("01508298", "00000000")  # em teste: só visível para estes utilizadores


def _f2_acesso(user):
    return user.is_authenticated and user.username in FERIAS2_UTILIZADORES


FERIAS2_ARTIGO_ID = {"FAAM": 3, "FTSM": 2, "FACM": 1, "ACTM": 5}
# civis: mesmos tipos (sem «tipo outras"), artigos próprios
FERIAS2_ARTIGO_ID_CIVIS = {"faam": 9, "ftsm": 10, "facm": 8}


def _f2_civil(user):
    ident = getattr(user, "pessoa_vinculada_identificacao", None)
    return getattr(getattr(ident, "situacao_geral", None), "situacao_geral", None) == "Civil"


def _f2_militar(user):
    ident = getattr(user, "pessoa_vinculada_identificacao", None)
    return getattr(getattr(ident, "situacao_geral", None), "situacao_geral", None) == "Militar"


FERIAS2_ORDEM = [t[0] for t in FERIAS2_TIPOS]
FERIAS2_NOMES = {t[0]: t[2] for t in FERIAS2_TIPOS}


def _f2_bloqueio_ordem(tipo, stats):
    """Um tipo só pode ser planeado quando os tipos anteriores (pela ordem obrigatória) estão totalmente planeados."""
    for anterior in FERIAS2_ORDEM[:FERIAS2_ORDEM.index(tipo)]:
        st = stats.get(anterior, {})
        if st.get("total", 0) > 0 and st.get("por_planear", 0) > 0:
            return f"Primeiro tem de planear as {FERIAS2_NOMES[anterior]} (faltam {st['por_planear']} dia(s))."
    return ""


def _f2_feriados():
    return set(FeriadosGlobal.objects.values_list("data", flat=True))


def _f2_util(d, feriados):
    return d.isoweekday() not in (6, 7) and d not in feriados


def _f2_calcular(user, tipo, d1, d2, stats, feriados, excluir=None):
    """Calcula a licença a partir do 1.º e do último dia de férias (datas).
    Devolve dict com inicio, fim, dias, continuacao e erros (lista)."""
    from datetime import datetime as _dt, time as _t, timedelta as _td
    erros = []
    if d2 < d1:
        d1, d2 = d2, d1
    if not _f2_util(d1, feriados) or not _f2_util(d2, feriados):
        erros.append("O primeiro e o último dia têm de ser dias úteis.")
    dias = 0
    d = d1
    while d <= d2:
        if _f2_util(d, feriados):
            dias += 1
        d += _td(days=1)
    if dias == 0:
        erros.append("O período escolhido não tem dias úteis.")

    tz = timezone.get_current_timezone()
    inicio_d1 = timezone.make_aware(_dt.combine(d1, _t(8, 30)), tz)
    # continuação: outra situação acaba às 08h30 do 1.º dia -> começa aí e fica marcada como continuação
    outras = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(user=user, anulado=False)
    if excluir is not None:
        outras = outras.exclude(pk=excluir.pk)
    if _f2_civil(user):
        # civis: começam sempre às 08h30 do 1.º dia; continuação quando outra situação acaba nessa hora
        inicio = inicio_d1
        continuacao = outras.filter(data_hora_fim=inicio_d1).exists()
    else:
        # militares: toque de ordem do último dia útil anterior (sexta às 16h00, restantes dias às 17h00)
        anterior = d1 - _td(days=1)
        while not _f2_util(anterior, feriados):
            anterior -= _td(days=1)
        inicio = timezone.make_aware(_dt.combine(anterior, _t(16, 0) if anterior.isoweekday() == 5 else _t(17, 0)), tz)
        # continuação: se outra situação acaba depois do toque de ordem e até às 08h30 do 1.º dia,
        # a licença começa no fim dessa situação e fica marcada como continuação de licença
        fim_anterior = outras.filter(data_hora_fim__gt=inicio, data_hora_fim__lte=inicio_d1,
                                     data_hora_inicio__lt=inicio_d1).order_by("-data_hora_fim").values_list("data_hora_fim", flat=True).first()
        continuacao = fim_anterior is not None
        if continuacao:
            inicio = fim_anterior
    # apresentação às 08h30 do dia útil seguinte ao último dia
    seguinte = d2 + _td(days=1)
    while not _f2_util(seguinte, feriados):
        seguinte += _td(days=1)
    fim = timezone.make_aware(_dt.combine(seguinte, _t(8, 30)), tz)

    # ordem obrigatória: ano anterior -> tempo de serviço -> ano corrente -> tipo outras
    bloqueio = _f2_bloqueio_ordem(tipo, stats)
    if bloqueio:
        erros.append(bloqueio)
    # ... também no tempo: depois das férias dos tipos anteriores e antes das dos tipos seguintes
    indice = FERIAS2_ORDEM.index(tipo)
    ano_ref = d1.year
    inicio_ano = timezone.make_aware(_dt(ano_ref, 1, 1), tz)
    fim_ano = timezone.make_aware(_dt(ano_ref, 12, 31, 23, 59), tz)
    for l in outras.filter(artigo__isnull=False, data_hora_inicio__lte=fim_ano, data_hora_fim__gte=inicio_ano).select_related("artigo"):
        chave_l = _f2_chave(l)
        if not chave_l or chave_l == tipo:
            continue
        if FERIAS2_ORDEM.index(chave_l) < indice and l.data_hora_fim > inicio:
            erros.append(f"As {FERIAS2_NOMES[tipo]} têm de ser depois das {FERIAS2_NOMES[chave_l]} (talão n.º {l.id}, até {timezone.localtime(l.data_hora_fim):%d/%m/%Y %H:%M}).")
        elif FERIAS2_ORDEM.index(chave_l) > indice and l.data_hora_inicio < fim:
            erros.append(f"As {FERIAS2_NOMES[tipo]} têm de ser antes das {FERIAS2_NOMES[chave_l]} (talão n.º {l.id}, a partir de {timezone.localtime(l.data_hora_inicio):%d/%m/%Y %H:%M}).")
    saldo = stats.get(tipo, {}).get("por_planear", 0)
    if excluir is not None:
        saldo += _dias_efetivos_licenca(excluir)  # ao editar, os dias da própria licença voltam ao saldo
    if dias > saldo:
        erros.append(f"Só tem {saldo} dia(s) por planear neste tipo de férias (escolheu {dias}).")
    if excluir is not None and fim != excluir.data_hora_fim:
        seguinte_cont = outras.filter(continuacao_licenca=True, data_hora_inicio=excluir.data_hora_fim).first()
        if seguinte_cont:
            erros.append(f"A licença n.º {seguinte_cont.id} é continuação desta: a apresentação tem de manter-se a {timezone.localtime(excluir.data_hora_fim):%d/%m/%Y %H:%M} (ou altere/apague primeiro a n.º {seguinte_cont.id}).")
    sobrepostas = outras.filter(data_hora_inicio__lt=fim, data_hora_fim__gt=inicio).select_related("situacao_diaria")
    for o in sobrepostas[:3]:
        erros.append(f"Sobrepõe-se a uma situação já marcada ({o.situacao_diaria or 'situação'}: {timezone.localtime(o.data_hora_inicio):%d/%m/%Y %H:%M} a {timezone.localtime(o.data_hora_fim):%d/%m/%Y %H:%M}).")
    return {"d1": d1, "d2": d2, "inicio": inicio, "fim": fim, "dias": dias, "continuacao": continuacao, "erros": erros}


def _f2_chave(licenca):
    codigo = getattr(getattr(licenca, "artigo", None), "codigo_artigo", "") or ""
    for chave, cods in (("faam", ("FAAM", "FAAC")), ("ftsm", ("FTSM", "FTSC")), ("facm", ("FACM", "FACC")), ("fout", ("FRVM", "ACTM"))):
        if codigo in cods:
            return chave
    return None


def _f2_licenca_editavel(request, pk, contexto):
    """Licença de férias do próprio, não anulada, ainda não autorizada nem com passaporte, com o prazo aberto."""
    try:
        licenca = PessoaVinculadaSituacaoDiariaIndividual.objects.select_related("artigo").get(pk=int(pk), user=request.user)
    except (ValueError, PessoaVinculadaSituacaoDiariaIndividual.DoesNotExist):
        return None, "Licença inexistente."
    if not _f2_chave(licenca):
        return None, "Só é possível editar licenças para férias."
    if licenca.anulado or licenca.autorizacao or licenca.verificacao:
        return None, "Esta licença já não pode ser alterada (anulada, autorizada ou com passaporte)."
    if not contexto["prazo_aberto"]:
        return None, "O prazo para a marcação das férias está fechado."
    return licenca, None


def _f2_pedido(request, contexto):
    """Lê e valida tipo/datas do pedido; devolve (calculo, erro)."""
    from datetime import date as _date
    excluir = None
    editar = request.POST.get("editar") or request.GET.get("editar")
    if editar:
        excluir, erro = _f2_licenca_editavel(request, editar, contexto)
        if erro:
            return None, erro
    tipo = _f2_chave(excluir) if excluir else (request.POST.get("tipo") or request.GET.get("tipo"))
    if tipo == "fout" and _f2_civil(request.user):
        return None, "As «Férias tipo outras» não se aplicam a civis."
    if tipo not in dict((t[0], t) for t in FERIAS2_TIPOS):
        return None, "Escolha o tipo de férias."
    try:
        d1 = _date.fromisoformat(request.POST.get("inicio") or request.GET.get("inicio"))
        d2 = _date.fromisoformat(request.POST.get("fim") or request.GET.get("fim"))
    except (TypeError, ValueError):
        return None, "Escolha o primeiro e o último dia no calendário."
    if d1.year != contexto["ano_escolhido"] and d2.year != contexto["ano_escolhido"]:
        return None, "Os dias têm de ser do ano escolhido."
    return _f2_calcular(request.user, tipo, d1, d2, contexto["stats"], _f2_feriados(), excluir=excluir), None


def _f2_resposta(calc):
    return {
        "dias": calc["dias"], "continuacao": calc["continuacao"], "erros": calc["erros"],
        "inicio": f"{timezone.localtime(calc['inicio']):%d/%m/%Y %H:%M}",
        "fim": f"{timezone.localtime(calc['fim']):%d/%m/%Y %H:%M}",
    }


@login_required(login_url="/login/")
@user_passes_test(_f2_acesso, login_url='/acesso_negado/')
def area_individual_gestao_ferias2(request):
    contexto = _ferias_contexto(request)
    user = contexto["user"]
    ident = getattr(user, "pessoa_vinculada_identificacao", None)
    contexto["ferias2_civil"] = _f2_civil(user)
    contexto["ferias2_militar"] = _f2_militar(user) or contexto["ferias2_civil"]  # pode marcar no calendário
    contexto["ferias2_tipos"] = [
        {"chave": c, "nome": n, "stats": contexto["stats"][c]} for c, _codigo, n in FERIAS2_TIPOS if contexto["stats"][c]["total"] > 0
    ]
    # dias já ocupados por qualquer situação (não só férias): não se podem escolher
    from datetime import datetime as _dt, time as _t, timedelta as _td
    ano = contexto["ano_escolhido"]
    tzc = timezone.get_current_timezone()
    ocupados = {}
    for o in PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            user=user, anulado=False, data_hora_inicio__year__lte=ano, data_hora_fim__year__gte=ano).select_related("situacao_diaria"):
        d = max(timezone.localtime(o.data_hora_inicio).date(), _dt(ano, 1, 1).date())
        ultimo = min(timezone.localtime(o.data_hora_fim).date(), _dt(ano, 12, 31).date())
        while d <= ultimo:
            meio = timezone.make_aware(_dt.combine(d, _t(12, 0)), tzc)
            if o.data_hora_inicio < meio < o.data_hora_fim:
                ocupados.setdefault(d.isoformat(), {"s": str(o.situacao_diaria or "Situação"), "id": o.pk})
            d += _td(days=1)
    contexto["ferias2_ocupados"] = ocupados
    contexto["ferias2_bloqueios"] = {c: _f2_bloqueio_ordem(c, contexto["stats"]) for c in FERIAS2_ORDEM}
    for l in contexto["licencas_ferias"]:
        l.f2_chave = _f2_chave(l)
        l.f2_editavel = bool(l.f2_chave) and not (l.anulado or l.autorizacao or l.verificacao) and contexto["prazo_aberto"]
    return render(request, "gestao/ai/gestao/ferias2/index.html", contexto)


@login_required(login_url="/login/")
@user_passes_test(_f2_acesso, login_url='/acesso_negado/')
def area_individual_gestao_ferias2_simular(request):
    contexto = _ferias_contexto(request)
    calc, erro = _f2_pedido(request, contexto)
    if erro:
        return JsonResponse({"erros": [erro]})
    return JsonResponse(_f2_resposta(calc))


@login_required(login_url="/login/")
@user_passes_test(_f2_acesso, login_url='/acesso_negado/')
def area_individual_gestao_ferias2_marcar(request):
    if request.method != "POST":
        return JsonResponse({"erros": ["Pedido inválido."]}, status=405)
    contexto = _ferias_contexto(request)
    user = contexto["user"]
    ident = getattr(user, "pessoa_vinculada_identificacao", None)
    if not (_f2_militar(user) or _f2_civil(user)):
        return JsonResponse({"erros": ["A marcação no calendário está disponível apenas para militares e civis."]})
    if not contexto["prazo_aberto"]:
        return JsonResponse({"erros": ["O prazo para a marcação das férias está fechado."]})
    calc, erro = _f2_pedido(request, contexto)
    if erro:
        return JsonResponse({"erros": [erro]})
    if calc["erros"]:
        return JsonResponse(_f2_resposta(calc))
    codigo = dict((t[0], t[1]) for t in FERIAS2_TIPOS)[request.POST["tipo"]]
    licenca = PessoaVinculadaSituacaoDiariaIndividual(
        user=user, situacao_diaria_id=1,
        artigo_id=FERIAS2_ARTIGO_ID_CIVIS[request.POST["tipo"]] if _f2_civil(user) else FERIAS2_ARTIGO_ID[codigo],
        data_hora_inicio=calc["inicio"], data_hora_fim=calc["fim"], continuacao_licenca=calc["continuacao"],
    )
    try:
        with transaction.atomic():
            licenca.clean()  # mesma verificação de sobreposição do formulário
            licenca.save()
    except ValidationError as e:
        return JsonResponse({"erros": list(e.messages)})
    messages.success(request, f"Licença Para Férias adicionada com sucesso! (talão n.º {licenca.id})")
    return JsonResponse({"success": True})


@login_required(login_url="/login/")
@user_passes_test(_f2_acesso, login_url='/acesso_negado/')
def area_individual_gestao_ferias2_editar(request, pk=None):
    if request.method != "POST":
        return JsonResponse({"erros": ["Pedido inválido."]}, status=405)
    contexto = _ferias_contexto(request)
    licenca, erro = _f2_licenca_editavel(request, pk, contexto)
    if erro:
        return JsonResponse({"erros": [erro]})
    calc, erro = _f2_pedido(request, contexto)
    if erro:
        return JsonResponse({"erros": [erro]})
    if calc["erros"]:
        return JsonResponse(_f2_resposta(calc))
    licenca.data_hora_inicio = calc["inicio"]
    licenca.data_hora_fim = calc["fim"]
    licenca.continuacao_licenca = calc["continuacao"]
    try:
        with transaction.atomic():
            licenca.clean()
            licenca.save(update_fields=["data_hora_inicio", "data_hora_fim", "continuacao_licenca"])
    except ValidationError as e:
        return JsonResponse({"erros": list(e.messages)})
    messages.success(request, f"Licença n.º {licenca.id} alterada com sucesso!")
    return JsonResponse({"success": True})
