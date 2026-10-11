from django.contrib import messages
from django.http import HttpResponseRedirect, JsonResponse
from django.db import transaction
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from django.contrib.auth import update_session_auth_hash
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import user_passes_test, login_required
from modulos.gestao.decorators import *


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
    if request.method == 'POST':
        form = AlterarPasswordForm(data=request.POST, user=request.user)
        if form.is_valid():
            form.save()
            update_session_auth_hash(request, form.user)
            messages.success(request, 'Password alterada com sucesso!')
            return HttpResponseRedirect(reverse("area_individual_perfil"))
        else:
            messages.error(request, 'Algo está errado! A password não foi alterada.')
            return HttpResponseRedirect(reverse("area_individual_perfil_alterar_password"))
    else:
        form = AlterarPasswordForm(user=request.user)

        context = {'form': form}
        return render(request, 'gestao/ai/perfil/alterar_password.html', context)


# Alimentação - Semanas
def ai_alimentacao_semanas(request):
    user = request.user.id
    controlo_semanal_global = AlimentacaoSemanas.objects.all()
    controlo_semanal = AlimentacaoSemanas.objects.filter(Q(data_fim__gte=timezone.now()))
    marcacoes_semanais = AlimentacaoMarcacoesSemanais.objects.filter(Q(semana__data_fim__gte=timezone.now()))
    marcacoes_semanais_global = AlimentacaoMarcacoesSemanais.objects.all()

    context = {
        'user': user,
        'controlo_semanal': controlo_semanal,
        'controlo_semanal_global': controlo_semanal_global,
        'marcacoes_semanais': marcacoes_semanais,
        'marcacoes_semanais_global': marcacoes_semanais_global,
    }

    return render(request, 'gestao/ai/gestao/alimentacao/controlo_semanal/semanas.html', context)


# Alimentação - Semanas - ementa
def ai_alimentacao_ementa(request, pk=None):
    user = request.user.id
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)
    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(semana_id=pk, user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    feriado_data_inicio = AlimentacaoSemanas.objects.filter(id=pk, data_inicio__in=feriados)
    feriado_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_um__in=feriados)
    feriado_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_dois__in=feriados)
    feriado_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_tres__in=feriados)
    feriado_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_quatro__in=feriados)
    feriado_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_cinco__in=feriados)
    feriado_data_fim = AlimentacaoSemanas.objects.filter(id=pk, data_fim__in=feriados)

    fim_de_semana_data_inicio = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1)))
    fim_de_semana_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1)))
    fim_de_semana_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_inicio_mais_dois__week_day=7) | Q(data_inicio_mais_dois__week_day=1)))
    fim_de_semana_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_inicio_mais_tres__week_day=7) | Q(data_inicio_mais_tres__week_day=1)))
    fim_de_semana_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_inicio_mais_quatro__week_day=7) | Q(data_inicio_mais_quatro__week_day=1)))
    fim_de_semana_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_inicio_mais_cinco__week_day=7) | Q(data_inicio_mais_cinco__week_day=1)))
    fim_de_semana_data_fim = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_fim__week_day=7) | Q(data_fim__week_day=1)))

    form = AlimentacaoMarcacoesSemanaisForm(request.POST or None, request.FILES or None,
                                            initial={'user': user, 'semana': controlo_semanal.id})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Marcação semanal efetuada com sucesso!')
        return HttpResponseRedirect(reverse("ai_alimentacao_controlo_semanal_marcacao", kwargs={'pk': pk}))

    context = {
        "form": form,
        "controlo_semanal": controlo_semanal,
        "semana_ativa": semana_ativa,
        "marcacao_semanal": marcacao_semanal,

        "feriado_data_inicio": feriado_data_inicio,
        "feriado_data_inicio_mais_um": feriado_data_inicio_mais_um,
        "feriado_data_inicio_mais_dois": feriado_data_inicio_mais_dois,
        "feriado_data_inicio_mais_tres": feriado_data_inicio_mais_tres,
        "feriado_data_inicio_mais_quatro": feriado_data_inicio_mais_quatro,
        "feriado_data_inicio_mais_cinco": feriado_data_inicio_mais_cinco,
        "feriado_data_fim": feriado_data_fim,

        "fim_de_semana_data_inicio": fim_de_semana_data_inicio,
        "fim_de_semana_data_inicio_mais_um": fim_de_semana_data_inicio_mais_um,
        "fim_de_semana_data_inicio_mais_dois": fim_de_semana_data_inicio_mais_dois,
        "fim_de_semana_data_inicio_mais_tres": fim_de_semana_data_inicio_mais_tres,
        "fim_de_semana_data_inicio_mais_quatro": fim_de_semana_data_inicio_mais_quatro,
        "fim_de_semana_data_inicio_mais_cinco": fim_de_semana_data_inicio_mais_cinco,
        "fim_de_semana_data_fim": fim_de_semana_data_fim,
    }

    return render(request, 'gestao/ai/gestao/alimentacao/controlo_semanal/ementa.html', context)


# Alimentação - Controlo Semanal
@login_required(login_url="/login/")
def ai_alimentacao_controlo_semanal(request):
    user = request.user.id
    controlo_semanal_global = AlimentacaoSemanas.objects.all()
    controlo_semanal = AlimentacaoSemanas.objects.filter(Q(data_fim__gte=timezone.now()))
    marcacoes_semanais = AlimentacaoMarcacoesSemanais.objects.filter(Q(semana__data_fim__gte=timezone.now()))
    marcacoes_semanais_global = AlimentacaoMarcacoesSemanais.objects.all()

    context = {
        'user': user,
        'controlo_semanal': controlo_semanal,
        'controlo_semanal_global': controlo_semanal_global,
        'marcacoes_semanais': marcacoes_semanais,
        'marcacoes_semanais_global': marcacoes_semanais_global,
    }

    return render(request, 'gestao/ai/gestao/alimentacao/controlo_semanal/lista.html', context)


# Alimentação - Controlo Semanal - Global
@login_required(login_url="/login/")
def ai_alimentacao_controlo_semanal_global(request):
    user = request.user.id
    controlo_semanal_global = AlimentacaoSemanas.objects.all()
    controlo_semanal = AlimentacaoSemanas.objects.all()
    marcacoes_semanais = AlimentacaoMarcacoesSemanais.objects.all()
    marcacoes_semanais_global = AlimentacaoMarcacoesSemanais.objects.all()

    context = {
        'user': user,
        'controlo_semanal': controlo_semanal,
        'controlo_semanal_global': controlo_semanal_global,
        'marcacoes_semanais': marcacoes_semanais,
        'marcacoes_semanais_global': marcacoes_semanais_global,
    }

    return render(request, 'gestao/ai/gestao/alimentacao/controlo_semanal/lista_global.html', context)


@login_required(login_url="/login/")
def ai_alimentacao_controlo_semanal_marcacao(request, pk=None):
    user = request.user.id
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)
    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(semana_id=pk, user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    feriado_data_inicio = AlimentacaoSemanas.objects.filter(id=pk, data_inicio__in=feriados)
    feriado_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_um__in=feriados)
    feriado_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_dois__in=feriados)
    feriado_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_tres__in=feriados)
    feriado_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_quatro__in=feriados)
    feriado_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_cinco__in=feriados)
    feriado_data_fim = AlimentacaoSemanas.objects.filter(id=pk, data_fim__in=feriados)

    fim_de_semana_data_inicio = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1)))
    fim_de_semana_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1)))
    fim_de_semana_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_inicio_mais_dois__week_day=7) | Q(data_inicio_mais_dois__week_day=1)))
    fim_de_semana_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_inicio_mais_tres__week_day=7) | Q(data_inicio_mais_tres__week_day=1)))
    fim_de_semana_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_inicio_mais_quatro__week_day=7) | Q(data_inicio_mais_quatro__week_day=1)))
    fim_de_semana_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_inicio_mais_cinco__week_day=7) | Q(data_inicio_mais_cinco__week_day=1)))
    fim_de_semana_data_fim = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_fim__week_day=7) | Q(data_fim__week_day=1)))

    form = AlimentacaoMarcacoesSemanaisForm(request.POST or None, request.FILES or None,
                                            initial={'user': user, 'semana': controlo_semanal.id})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Marcação semanal efetuada com sucesso!')
        return HttpResponseRedirect(reverse("ai_alimentacao_controlo_semanal_marcacao", kwargs={'pk': pk}))

    context = {
        "form": form,
        "controlo_semanal": controlo_semanal,
        "semana_ativa": semana_ativa,
        "marcacao_semanal": marcacao_semanal,

        "feriado_data_inicio": feriado_data_inicio,
        "feriado_data_inicio_mais_um": feriado_data_inicio_mais_um,
        "feriado_data_inicio_mais_dois": feriado_data_inicio_mais_dois,
        "feriado_data_inicio_mais_tres": feriado_data_inicio_mais_tres,
        "feriado_data_inicio_mais_quatro": feriado_data_inicio_mais_quatro,
        "feriado_data_inicio_mais_cinco": feriado_data_inicio_mais_cinco,
        "feriado_data_fim": feriado_data_fim,

        "fim_de_semana_data_inicio": fim_de_semana_data_inicio,
        "fim_de_semana_data_inicio_mais_um": fim_de_semana_data_inicio_mais_um,
        "fim_de_semana_data_inicio_mais_dois": fim_de_semana_data_inicio_mais_dois,
        "fim_de_semana_data_inicio_mais_tres": fim_de_semana_data_inicio_mais_tres,
        "fim_de_semana_data_inicio_mais_quatro": fim_de_semana_data_inicio_mais_quatro,
        "fim_de_semana_data_inicio_mais_cinco": fim_de_semana_data_inicio_mais_cinco,
        "fim_de_semana_data_fim": fim_de_semana_data_fim,
    }

    return render(request, 'gestao/ai/gestao/alimentacao/controlo_semanal/marcacao.html', context)


@login_required(login_url="/login/")
def ai_alimentacao_controlo_semanal_marcacao_editar(request, pk=None, pkk=None):
    user = request.user.id
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    marcacao_semanal = get_object_or_404(AlimentacaoMarcacoesSemanais, id=pkk)
    form = AlimentacaoMarcacoesSemanaisForm(request.POST or None, request.FILES or None, instance=marcacao_semanal)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    feriado_data_inicio = AlimentacaoSemanas.objects.filter(id=pk, data_inicio__in=feriados)
    feriado_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_um__in=feriados)
    feriado_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_dois__in=feriados)
    feriado_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_tres__in=feriados)
    feriado_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_quatro__in=feriados)
    feriado_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_cinco__in=feriados)
    feriado_data_fim = AlimentacaoSemanas.objects.filter(id=pk, data_fim__in=feriados)

    fim_de_semana_data_inicio = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1)))
    fim_de_semana_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1)))
    fim_de_semana_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_inicio_mais_dois__week_day=7) | Q(data_inicio_mais_dois__week_day=1)))
    fim_de_semana_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_inicio_mais_tres__week_day=7) | Q(data_inicio_mais_tres__week_day=1)))
    fim_de_semana_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_inicio_mais_quatro__week_day=7) | Q(data_inicio_mais_quatro__week_day=1)))
    fim_de_semana_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_inicio_mais_cinco__week_day=7) | Q(data_inicio_mais_cinco__week_day=1)))
    fim_de_semana_data_fim = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_fim__week_day=7) | Q(data_fim__week_day=1)))

    if request.user.id == marcacao_semanal.user_id and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Marcação semanal efetuada com sucesso!')
        return HttpResponseRedirect(reverse("ai_alimentacao_controlo_semanal_marcacao", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "marcacao_semanal": marcacao_semanal,
        "controlo_semanal": controlo_semanal,

        "feriado_data_inicio": feriado_data_inicio,
        "feriado_data_inicio_mais_um": feriado_data_inicio_mais_um,
        "feriado_data_inicio_mais_dois": feriado_data_inicio_mais_dois,
        "feriado_data_inicio_mais_tres": feriado_data_inicio_mais_tres,
        "feriado_data_inicio_mais_quatro": feriado_data_inicio_mais_quatro,
        "feriado_data_inicio_mais_cinco": feriado_data_inicio_mais_cinco,
        "feriado_data_fim": feriado_data_fim,

        "fim_de_semana_data_inicio": fim_de_semana_data_inicio,
        "fim_de_semana_data_inicio_mais_um": fim_de_semana_data_inicio_mais_um,
        "fim_de_semana_data_inicio_mais_dois": fim_de_semana_data_inicio_mais_dois,
        "fim_de_semana_data_inicio_mais_tres": fim_de_semana_data_inicio_mais_tres,
        "fim_de_semana_data_inicio_mais_quatro": fim_de_semana_data_inicio_mais_quatro,
        "fim_de_semana_data_inicio_mais_cinco": fim_de_semana_data_inicio_mais_cinco,
        "fim_de_semana_data_fim": fim_de_semana_data_fim,
    }

    return render(request, 'gestao/ai/gestao/alimentacao/controlo_semanal/marcacao_editar.html', context)


# Área Individual - Gestão
@login_required(login_url="/login/")
def area_individual_gestao(request):
    return render(request, 'gestao/ai/gestao/index.html')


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
            return base + "editar/", base + "apagar/", print_url
        if codigo == "FACM":
            base = f"/gestao/area_individual/gestao/ferias/ano_corrente/{licenca.id}/"
            return base + "editar/", base + "apagar/", print_url
        if codigo == "FTSM":
            base = f"/gestao/area_individual/gestao/ferias/tempo_servico/{licenca.id}/"
            return base + "editar/", base + "apagar/", print_url
        if codigo in ("FRVM", "ACTM"):
            base = f"/gestao/area_individual/gestao/ferias/outros/{licenca.id}/"
            return base + "editar/", base + "apagar/", print_url
    else:
        if codigo == "FAAC":
            base = f"/gestao/area_individual/gestao/ferias/ano_anterior/civis/{licenca.id}/"
            return base + "editar/", base + "apagar/", print_url
        if codigo == "FACC":
            base = f"/gestao/area_individual/gestao/ferias/ano_corrente/civis/{licenca.id}/"
            return base + "editar/", base + "apagar/", print_url
        if codigo == "FTSC":
            base = f"/gestao/area_individual/gestao/ferias/tempo_servico/civis/{licenca.id}/"
            return base + "editar/", base + "apagar/", print_url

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


@login_required(login_url="/login/")
def area_individual_gestao_ferias(request):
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

    return render(request, "gestao/ai/gestao/ferias/index.html", context)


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


# Área Individual - Gestão - Férias - Civis -  Tempo Serviço - Apagar
@login_required(login_url="/login/")
def area_individual_gestao_ferias_tempo_servico_civis_apagar(request, pk=None):
    user = request.user.id
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pk)
    form = SituacaoDiariaLicencaParaFeriasTempoDeServicoCivisForm(request.POST or None, request.FILES or None,
                                                                  instance=situacao)

    if request.user.id == situacao.user_id and request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Licença Para Férias apagada com sucesso!')

        return HttpResponseRedirect(reverse("area_individual_gestao_ferias"))
    else:
        context = {
            "user": user,
            "form": form,
            "situacao": situacao,
        }

    return render(request,
                  'gestao/ai/gestao/ferias/civis/tempo_servico/apagar.html',
                  context)


# Área Individual - Gestão - Férias - Civis -  Ano Corrente - Apagar
@login_required(login_url="/login/")
def area_individual_gestao_ferias_ano_corrente_civis_apagar(request, pk=None):
    user = request.user.id
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pk)
    form = SituacaoDiariaLicencaParaFeriasAnoCorrenteCivisForm(request.POST or None, request.FILES or None,
                                                               instance=situacao)

    if request.user.id == situacao.user_id and request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Licença Para Férias apagada com sucesso!')

        return HttpResponseRedirect(reverse("area_individual_gestao_ferias"))
    else:
        context = {
            "user": user,
            "form": form,
            "situacao": situacao,
        }

    return render(request,
                  'gestao/ai/gestao/ferias/civis/ano_corrente/apagar.html',
                  context)


# Área Individual - Gestão - Férias - Civis -  Ano Anterior - Apagar
@login_required(login_url="/login/")
def area_individual_gestao_ferias_ano_anterior_civis_apagar(request, pk=None):
    user = request.user.id
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pk)
    form = SituacaoDiariaLicencaParaFeriasAnoAnteriorCivisForm(request.POST or None, request.FILES or None,
                                                               instance=situacao)

    if request.user.id == situacao.user_id and request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Licença Para Férias apagada com sucesso!')

        return HttpResponseRedirect(reverse("area_individual_gestao_ferias"))
    else:
        context = {
            "user": user,
            "form": form,
            "situacao": situacao,
        }

    return render(request,
                  'gestao/ai/gestao/ferias/civis/ano_anterior/apagar.html',
                  context)


# Área Individual - Gestão - Férias - Outros - Apagar
@login_required(login_url="/login/")
def area_individual_gestao_ferias_outros_apagar(request, pk=None):
    user = request.user.id
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pk)
    form = SituacaoDiariaLicencaParaFeriasOutrosForm(request.POST or None, request.FILES or None,
                                                     instance=situacao)

    if request.user.id == situacao.user_id and request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Licença Para Férias apagada com sucesso!')

        return HttpResponseRedirect(reverse("area_individual_gestao_ferias"))
    else:
        context = {
            "user": user,
            "form": form,
            "situacao": situacao,
        }

    return render(request,
                  'gestao/ai/gestao/ferias/militares/outros/apagar.html',
                  context)


# Área Individual - Gestão - Férias - Tempo Serviço - Apagar
@login_required(login_url="/login/")
def area_individual_gestao_ferias_tempo_servico_apagar(request, pk=None):
    user = request.user.id
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pk)
    form = SituacaoDiariaLicencaParaFeriasTempoDeServicoForm(request.POST or None, request.FILES or None,
                                                             instance=situacao)

    if request.user.id == situacao.user_id and request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Licença Para Férias apagada com sucesso!')

        return HttpResponseRedirect(reverse("area_individual_gestao_ferias"))
    else:
        context = {
            "user": user,
            "form": form,
            "situacao": situacao,
        }

    return render(request,
                  'gestao/ai/gestao/ferias/militares/tempo_servico/apagar.html',
                  context)


# Área Individual - Gestão - Férias - Ano Corrente - Apagar
@login_required(login_url="/login/")
def area_individual_gestao_ferias_ano_corrente_apagar(request, pk=None):
    user = request.user.id
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pk)
    form = SituacaoDiariaLicencaParaFeriasAnoCorrenteForm(request.POST or None, request.FILES or None,
                                                          instance=situacao)

    if request.user.id == situacao.user_id and request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Licença Para Férias apagada com sucesso!')

        return HttpResponseRedirect(reverse("area_individual_gestao_ferias"))
    else:
        context = {
            "user": user,
            "form": form,
            "situacao": situacao,
        }

    return render(request,
                  'gestao/ai/gestao/ferias/militares/ano_corrente/apagar.html',
                  context)


# Área Individual - Gestão - Férias - Ano Anterior - Apagar
@login_required(login_url="/login/")
def area_individual_gestao_ferias_ano_anterior_apagar(request, pk=None):
    user = request.user.id
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pk)
    form = SituacaoDiariaLicencaParaFeriasAnoAnteriorForm(request.POST or None, request.FILES or None,
                                                          instance=situacao)

    if request.user.id == situacao.user_id and request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Licença Para Férias apagada com sucesso!')

        return HttpResponseRedirect(reverse("area_individual_gestao_ferias"))
    else:
        context = {
            "user": user,
            "form": form,
            "situacao": situacao,
        }

    return render(request,
                  'gestao/ai/gestao/ferias/militares/ano_anterior/apagar.html',
                  context)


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
    licencas_associadas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user_id=pk)
        &
        Q(gestao_dia_merito_id=pkk)
    )

    context = {
        "user": user,
        "merito": merito,
        "licencas_associadas": licencas_associadas,
    }

    return render(request,
                  'gestao/ai/gestao/dias_merito_dispensa/merito/verificacao.html',
                  context)


# Área Individual - Gestão - Mérito FND - Verificação
@login_required(login_url="/login/")
def area_individual_gestao_merito_fnd_individual_verificacao(request, pkk=None):
    pk = request.user.id
    user = get_object_or_404(User, id=pk)
    merito = get_object_or_404(PessoaVinculadaGestaoDiasMerito, id=pkk)
    licencas_associadas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user_id=pk)
        &
        Q(gestao_dia_merito_id=pkk)
    )

    context = {
        "user": user,
        "merito": merito,
        "licencas_associadas": licencas_associadas,
    }

    return render(request,
                  'gestao/ai/gestao/dias_merito_dispensa/merito_fnd/verificacao.html',
                  context)


# Área Individual - Gestão - Dispensa - Verificação
@login_required(login_url="/login/")
def area_individual_gestao_dispensa_individual_verificacao(request, pkk=None):
    pk = request.user.id
    user = get_object_or_404(User, id=pk)
    dispensa = get_object_or_404(PessoaVinculadaGestaoDiasMerito, id=pkk)
    licencas_associadas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user_id=pk)
        &
        Q(gestao_dia_merito_id=pkk)
    )

    context = {
        "user": user,
        "dispensa": dispensa,
        "licencas_associadas": licencas_associadas,
    }

    return render(request,
                  'gestao/ai/gestao/dias_merito_dispensa/dispensa/verificacao.html',
                  context)


# Situações Diárias - Licenças - Passaporte - Imprimir
@login_required(login_url="/login/")
def area_individual_licenca_ferias_passaporte(request, pkk=None):
    pk = request.user.id
    user = get_object_or_404(User, id=pk)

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
