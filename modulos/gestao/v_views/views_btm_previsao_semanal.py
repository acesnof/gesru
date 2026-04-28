from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.filters import *
from modulos.gestao.decorators import *
from django.db.models import Q
from datetime import timedelta
from modulos.qop.models import *
from datetime import datetime
from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.gestao.decorators import *
from django.db.models import Q, Count, F, Max
from django.db.models import Sum
from datetime import timedelta
from modulos.qop.models import QOPCargoPostoPessoal
from datetime import timedelta, date
from django.db.models import Count
from django.db.models.functions import TruncMonth, TruncDay
import json
from django.http import JsonResponse

@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_imprimir(request):

    get_oficiais = request.GET.get('oficial')
    get_sargentos = request.GET.get('sargento')
    get_pracas = request.GET.get('praca')
    get_civis = request.GET.get('civil')

    if (get_oficiais != '' and get_oficiais is not None) or (get_sargentos != '' and get_sargentos is not None) or (get_pracas != '' and get_pracas is not None) or (get_civis != '' and get_civis is not None):

        if get_oficiais != '' and get_oficiais is not None:
            oficiais = "Oficial"
            ofi = 1
        else:
            oficiais = ""
            ofi = 0

        if get_sargentos != '' and get_sargentos is not None:
            sargentos = "Sargento"
            sar = 1
        else:
            sargentos = ""
            sar = 0

        if get_pracas != '' and get_pracas is not None:
            pracas = "Praça"
            pra = 1
        else:
            pracas = ""
            pra = 0

        if get_civis != '' and get_civis is not None:
            civis = "Civil"
            civ = 1
        else:
            civis = ""
            civ = 0

    else:
        oficiais = "Oficial"
        sargentos = "Sargento"
        pracas = "Praça"
        civis = "Civil"
        ofi = 1
        sar = 1
        pra = 1
        civ = 1


    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_atual_date = hoje.strftime("%V")
    semana_atual = (int(semana_atual_date))

    semana_futura_date = hoje_mais_15_dias.strftime("%V")
    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    data_convertida_dezembro = data_convertida.month == 12

    previsao = data_convertida.date() > hoje.date()

    # Previsão Semanal

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    check_seg = data_1.isoweekday() == 1
    check_ter = data_1.isoweekday() == 2
    check_qua = data_1.isoweekday() == 3
    check_qui = data_1.isoweekday() == 4
    check_sex = data_1.isoweekday() == 5
    check_sab = data_1.isoweekday() == 6
    check_dom = data_1.isoweekday() == 7

    pessoas_vinculadas_previsao_semanal = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso=oficiais) |
         Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso=sargentos) |
         Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso=pracas) |
         Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral=civis)) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    context = {
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_previsao_semanal': pessoas_vinculadas_previsao_semanal,
        'check_seg': check_seg,
        'check_ter': check_ter,
        'check_qua': check_qua,
        'check_qui': check_qui,
        'check_sex': check_sex,
        'check_sab': check_sab,
        'check_dom': check_dom,
        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,
        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,
        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,
        "previsao": previsao,
        "ofi": ofi,
        "sar": sar,
        "pra": pra,
        "civ": civ,
    }

    return render(request, 'gestao/btm/secretaria/imprimir_previsao_semanal.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_dashboard_lembretes(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    lembretes_check = 1
    lembretes = get_object_or_404(PessoaVinculadaLembretes, user_id=pk)

    form = PessoaVinculadaLembretesForm(request.POST or None, request.FILES or None, instance=lembretes)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Lembretes editados com sucesso!')
        return HttpResponseRedirect(reverse("btm_secretaria_dashboard"))

    user = request.user.id

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_atual_date = hoje.strftime("%V")
    semana_atual = (int(semana_atual_date))

    semana_futura_date = hoje_mais_15_dias.strftime("%V")
    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    data_convertida_dezembro = data_convertida.month == 12

    previsao = data_convertida.date() > hoje.date()

    aniversariantes = PessoaVinculadaNaturalidade.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        data_nascimento__month=timezone.now().month) & Q(
        data_nascimento__day=timezone.now().day))

    # Previsão Semanal

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    check_seg = data_1.isoweekday() == 1
    check_ter = data_1.isoweekday() == 2
    check_qua = data_1.isoweekday() == 3
    check_qui = data_1.isoweekday() == 4
    check_sex = data_1.isoweekday() == 5
    check_sab = data_1.isoweekday() == 6
    check_dom = data_1.isoweekday() == 7

    gestao_contratual = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        (Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV") |
         Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC")))

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    pessoas_vinculadas_previsao_semanal = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    # Mapa Diário

    hoje_md = data_convertida.date()

    segunda_feira_normal = hoje_md.isoweekday() == 1 and hoje_md not in feriados and (
            (hoje_md - datetime.timedelta(days=3)) not in feriados)

    terca_feira_normal = hoje_md.isoweekday() == 2 and hoje_md not in feriados and (
            (hoje_md - datetime.timedelta(days=1)) not in feriados)

    quarta_feira_normal = hoje_md.isoweekday() == 3 and hoje_md not in feriados and (
            (hoje_md - datetime.timedelta(days=1)) not in feriados)

    quinta_feira_normal = hoje_md.isoweekday() == 4 and hoje_md not in feriados and (
            (hoje_md - datetime.timedelta(days=1)) not in feriados)

    sexta_feira_normal = hoje_md.isoweekday() == 5 and hoje_md not in feriados and (
            (hoje_md - datetime.timedelta(days=1)) not in feriados)

    segunda_feira_e_sexta_feira_foi_feriado = hoje_md.isoweekday() == 1 and hoje_md not in feriados and (
            (hoje_md - datetime.timedelta(days=3)) in feriados)

    terca_feira_e_segunda_feira_foi_feriado = hoje_md.isoweekday() == 2 and hoje_md not in feriados and (
            (hoje_md - datetime.timedelta(days=1)) in feriados)

    quarta_feira_e_terca_feira_foi_feriado = hoje_md.isoweekday() == 3 and hoje_md not in feriados and (
            (hoje_md - datetime.timedelta(days=1)) in feriados)

    quinta_feira_e_quarta_feira_foi_feriado = hoje_md.isoweekday() == 4 and hoje_md not in feriados and (
            (hoje_md - datetime.timedelta(days=1)) in feriados)

    sexta_feira_e_quinta_feira_foi_feriado = hoje_md.isoweekday() == 5 and hoje_md not in feriados and (
            (hoje_md - datetime.timedelta(days=1)) in feriados)

    sexta_feira_e_segunda_feira_e_feriado = hoje_md.isoweekday() == 5 and (
                (hoje_md + datetime.timedelta(days=3)) in feriados)

    # DOIS DIAS SEGUIDOS FERIADOS

    segunda_feira_e_quinta_feira_e_sexta_feira_foram_feriados = hoje_md.isoweekday() == 1 and hoje_md not in feriados and (
            ((hoje_md - datetime.timedelta(days=3)) in feriados) and (
                (hoje_md - datetime.timedelta(days=4)) in feriados))

    terca_feira_e_sexta_feira_e_segunda_feira_foram_feriados = hoje_md.isoweekday() == 2 and hoje_md not in feriados and (
            ((hoje_md - datetime.timedelta(days=1)) in feriados) and (
                (hoje_md - datetime.timedelta(days=4)) in feriados))

    quarta_feira_e_segunda_e_terca_feira_foram_feriados = hoje_md.isoweekday() == 3 and hoje_md not in feriados and (
            ((hoje_md - datetime.timedelta(days=1)) in feriados) and (
                (hoje_md - datetime.timedelta(days=2)) in feriados))

    quinta_feira_e_terca_feira_e_quarta_feira_foram_feriados = hoje_md.isoweekday() == 4 and hoje_md not in feriados and (
            ((hoje_md - datetime.timedelta(days=1)) in feriados) and (
                (hoje_md - datetime.timedelta(days=2)) in feriados))

    sexta_feira_e_quarta_feira_e_quinta_feira_foram_feriados = hoje_md.isoweekday() == 5 and hoje_md not in feriados and (
            ((hoje_md - datetime.timedelta(days=1)) in feriados) and (
                (hoje_md - datetime.timedelta(days=2)) in feriados))

    sexta_feira_e_segunda_feira_e_terca_feira_sao_feriados = hoje_md.isoweekday() == 5 and hoje_md not in feriados and (
            ((hoje_md + datetime.timedelta(days=3)) in feriados) and (
                (hoje_md + datetime.timedelta(days=4)) in feriados))

    dia_feriado = hoje_md in feriados
    dia_anterior_feriado = (hoje_md - datetime.timedelta(days=1)) in feriados
    dia_posterior_feriado = (hoje_md + datetime.timedelta(days=1)) in feriados
    fim_de_semana = hoje_md.isoweekday() == 6 and hoje_md.isoweekday() == 7

    # LICENÇAS

    # LICENÇA - Artigo referidos a toque de ordem do dia útil anterior

    if previsao:
        btm_lancamento_os_licencas_inicio_to_dia_util_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(continuacao_licenca=False)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_inicio__date=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licencas_inicio_to_dia_util_anterior_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(continuacao_licenca=False)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=2))
            &
            Q(data_hora_inicio__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licencas_inicio_to_dia_util_anterior_sexta_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(continuacao_licenca=False)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=3))
            &
            Q(data_hora_inicio__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licencas_inicio_to_dia_util_anterior_quinta_e_sexta_feira_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(continuacao_licenca=False)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=4))
            &
            Q(data_hora_inicio__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(continuacao_licenca=False)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_fim__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        # LICENÇA - Artigo referidos a toque de ordem do dia útil anterior - CONTINUAÇÃO DE LICENÇA

        btm_lancamento_os_licencas_inicio_to_dia_util_anterior_continuacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(continuacao_licenca=True)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_inicio__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao_continuacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(continuacao_licenca=True)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_fim__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        # LICENÇA - Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_inicio = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
            &
            Q(data_hora_inicio__date=data_convertida)

        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
            &
            Q(data_hora_fim__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
            &
            Q(data_hora_fim__date__gte=data_convertida - timedelta(days=2))
            &
            Q(data_hora_fim__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_sexta_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
            &
            Q(data_hora_fim__date__gte=data_convertida - timedelta(days=3))
            &
            Q(data_hora_fim__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_dia_anterior_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
            &
            Q(data_hora_fim__date=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        # LICENÇA - Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_inicio__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=2))
            &
            Q(data_hora_inicio__date__lte=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sexta_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=3))
            &
            Q(data_hora_inicio__date__lte=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_quinta_e_sexta_feira_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=4))
            &
            Q(data_hora_inicio__date__lte=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_fim__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_fim__date__gte=data_convertida - timedelta(days=2))
            &
            Q(data_hora_fim__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_sexta_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_fim__date__gte=data_convertida - timedelta(days=3))
            &
            Q(data_hora_fim__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_dia_anterior_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_fim__date=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    else:
        btm_lancamento_os_licencas_inicio_to_dia_util_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(continuacao_licenca=False)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_inicio__date=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licencas_inicio_to_dia_util_anterior_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(continuacao_licenca=False)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=2))
            &
            Q(data_hora_inicio__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licencas_inicio_to_dia_util_anterior_sexta_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(continuacao_licenca=False)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=3))
            &
            Q(data_hora_inicio__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licencas_inicio_to_dia_util_anterior_quinta_e_sexta_feira_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(continuacao_licenca=False)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=4))
            &
            Q(data_hora_inicio__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(continuacao_licenca=False)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_fim__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        # LICENÇA - Artigo referidos a toque de ordem do dia útil anterior - CONTINUAÇÃO DE LICENÇA

        btm_lancamento_os_licencas_inicio_to_dia_util_anterior_continuacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(continuacao_licenca=True)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_inicio__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao_continuacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(continuacao_licenca=True)
            &
            Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
            &
            Q(data_hora_fim__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        # LICENÇA - Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_inicio = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
            &
            Q(data_hora_inicio__date=data_convertida)

        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
            &
            Q(data_hora_fim__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
            &
            Q(data_hora_fim__date__gte=data_convertida - timedelta(days=2))
            &
            Q(data_hora_fim__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_sexta_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
            &
            Q(data_hora_fim__date__gte=data_convertida - timedelta(days=3))
            &
            Q(data_hora_fim__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_dia_anterior_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
            &
            Q(data_hora_fim__date=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        # LICENÇA - Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_inicio__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=2))
            &
            Q(data_hora_inicio__date__lte=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sexta_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=3))
            &
            Q(data_hora_inicio__date__lte=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_quinta_e_sexta_feira_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=4))
            &
            Q(data_hora_inicio__date__lte=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_fim__date=data_convertida)
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_fim__date__gte=data_convertida - timedelta(days=2))
            &
            Q(data_hora_fim__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_sexta_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_fim__date__gte=data_convertida - timedelta(days=3))
            &
            Q(data_hora_fim__date__lte=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_dia_anterior_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
            &
            Q(situacao_diaria__situacao="Licença") & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True) & Q(
                verificacao=True)
            &
            Q(
                artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
            &
            Q(data_hora_fim__date=data_convertida - timedelta(days=1))
        ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    btm_lancamento_os_cit_inicio_segunda_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__codigo_situacao="CIT1")
        &
        Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=3))
        &
        Q(data_hora_inicio__date__lte=data_convertida)

    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    btm_lancamento_os_cit_inicio_sexta_feira_ou_segunda_feira_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__codigo_situacao="CIT1")
        &
        Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=4))
        &
        Q(data_hora_inicio__date__lte=data_convertida)

    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    btm_lancamento_os_cit_inicio_normal = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__codigo_situacao="CIT1")
        &
        Q(data_hora_inicio__date=data_convertida)

    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    btm_lancamento_os_cit_inicio_dia_anterior_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__codigo_situacao="CIT1")
        &
        Q(data_hora_inicio__date__gte=data_convertida - timedelta(days=2))
        &
        Q(data_hora_inicio__date__lte=data_convertida)

    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    btm_lancamento_os_cit_apresentacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__codigo_situacao="CIT1")
        &
        Q(data_hora_fim__date=data_convertida)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    btm_lancamento_os_cit_apresentacao_segunda_feira = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__codigo_situacao="CIT1")
        &
        Q(data_hora_fim__date__gte=data_convertida - timedelta(days=2))
        &
        Q(data_hora_fim__date__lte=data_convertida)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    btm_lancamento_os_cit_apresentacao_segunda_sexta_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__codigo_situacao="CIT1")
        &
        Q(data_hora_fim__date__gte=data_convertida - timedelta(days=3))
        &
        Q(data_hora_fim__date__lte=data_convertida)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    btm_lancamento_os_cit_apresentacao_dia_anterior_feriado = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__codigo_situacao="CIT1")
        &
        Q(data_hora_fim__date=data_convertida - timedelta(days=1))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    btm_lancamento_os_baixa_hospitalar_inicio = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__codigo_situacao="BH01")
        &
        Q(data_hora_inicio__date=(data_convertida - timedelta(days=1)))

    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    btm_lancamento_os_baixa_hospitalar_apresentacao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__codigo_situacao="BH01")
        &
        Q(data_hora_fim__date=data_convertida)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    a = btm_lancamento_os_licencas_inicio_to_dia_util_anterior and (
            terca_feira_normal or quarta_feira_normal or quinta_feira_normal or sexta_feira_normal)
    b = btm_lancamento_os_licencas_inicio_to_dia_util_anterior_feriado and (
            quarta_feira_e_terca_feira_foi_feriado or quinta_feira_e_quarta_feira_foi_feriado or sexta_feira_e_quinta_feira_foi_feriado)
    c = btm_lancamento_os_licencas_inicio_to_dia_util_anterior_sexta_feira and segunda_feira_normal
    d = btm_lancamento_os_licencas_inicio_to_dia_util_anterior_quinta_e_sexta_feira_feriado and (
            segunda_feira_e_sexta_feira_foi_feriado or terca_feira_e_segunda_feira_foi_feriado)
    e = btm_lancamento_os_licencas_inicio_to_dia_util_anterior_continuacao and (
            terca_feira_normal or quarta_feira_normal or quinta_feira_normal or sexta_feira_normal)
    f = btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_inicio
    g = btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos and (
            terca_feira_normal or quarta_feira_normal or quinta_feira_normal or sexta_feira_normal)
    h = btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_feriado and (
            quarta_feira_e_terca_feira_foi_feriado or quinta_feira_e_quarta_feira_foi_feriado or sexta_feira_e_quinta_feira_foi_feriado)
    i = btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sexta_feira and segunda_feira_normal
    j = btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_quinta_e_sexta_feira_feriado and (
            segunda_feira_e_sexta_feira_foi_feriado or terca_feira_e_segunda_feira_foi_feriado)
    k = btm_lancamento_os_cit_inicio_segunda_feira and segunda_feira_normal
    l = btm_lancamento_os_cit_inicio_dia_anterior_feriado and (
            quarta_feira_e_terca_feira_foi_feriado or quinta_feira_e_quarta_feira_foi_feriado or sexta_feira_e_quinta_feira_foi_feriado)
    m = btm_lancamento_os_cit_inicio_sexta_feira_ou_segunda_feira_feriado and (
            segunda_feira_e_sexta_feira_foi_feriado or terca_feira_e_segunda_feira_foi_feriado)
    n = btm_lancamento_os_cit_inicio_normal and (
            terca_feira_normal or quarta_feira_normal or quinta_feira_normal or sexta_feira_normal)

    aa = btm_lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao
    ab = btm_lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao_continuacao
    ac = btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao and (
            terca_feira_normal or quarta_feira_normal or quinta_feira_normal or sexta_feira_normal)
    ad = btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_feira and segunda_feira_normal
    ae = btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_sexta_feriado and (
            segunda_feira_e_sexta_feira_foi_feriado or terca_feira_e_segunda_feira_foi_feriado)
    af = btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_dia_anterior_feriado and (
            quarta_feira_e_terca_feira_foi_feriado or quinta_feira_e_quarta_feira_foi_feriado or sexta_feira_e_quinta_feira_foi_feriado)
    ag = btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_feira and segunda_feira_normal
    ah = btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_sexta_feriado and (
            segunda_feira_e_sexta_feira_foi_feriado or terca_feira_e_segunda_feira_foi_feriado)
    ai = btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_dia_anterior_feriado and (
            quarta_feira_e_terca_feira_foi_feriado or quinta_feira_e_quarta_feira_foi_feriado or sexta_feira_e_quinta_feira_foi_feriado)
    aj = btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao and (
            terca_feira_normal or quarta_feira_normal or quinta_feira_normal or sexta_feira_normal)
    ak = btm_lancamento_os_cit_apresentacao_segunda_feira and segunda_feira_normal
    al = btm_lancamento_os_cit_apresentacao and (
            terca_feira_normal or quarta_feira_normal or quinta_feira_normal or sexta_feira_normal)
    am = btm_lancamento_os_cit_apresentacao_segunda_sexta_feriado and (
            segunda_feira_e_sexta_feira_foi_feriado or terca_feira_e_segunda_feira_foi_feriado)
    an = btm_lancamento_os_cit_apresentacao_dia_anterior_feriado and (
            quarta_feira_e_terca_feira_foi_feriado or quinta_feira_e_quarta_feira_foi_feriado or sexta_feira_e_quinta_feira_foi_feriado)

    ao = btm_lancamento_os_baixa_hospitalar_apresentacao

    anexo_licencas = aa or ab or ac or ad or ae or af or ag or ah or ai or aj or ak or al or am or an
    anexo_cit = k or l or m or n
    inicio = a or b or c or d or e or f or g or h or i or j or l or m or n
    apresentacao = aa or ab or ac or ad or ae or af or ag or ah or ai or aj or ak or al or am or an or ao

    btm_nr_oficiais_efetivos_organicos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_nr_sargentos_efetivos_organicos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_nr_pracas_efetivos_organicos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_nr_civis_efetivos_organicos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_nr_efetivos_organicos = btm_nr_oficiais_efetivos_organicos + btm_nr_sargentos_efetivos_organicos + btm_nr_pracas_efetivos_organicos + btm_nr_civis_efetivos_organicos

    btm_nr_oficiais_efetivos_nao_organicos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_nr_sargentos_efetivos_nao_organicos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_nr_pracas_efetivos_nao_organicos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_nr_civis_efetivos_nao_organicos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_nr_efetivos_nao_organicos = btm_nr_oficiais_efetivos_nao_organicos + btm_nr_sargentos_efetivos_nao_organicos + btm_nr_pracas_efetivos_nao_organicos + btm_nr_civis_efetivos_nao_organicos

    btm_nr_oficiais_efetivos_adidos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    btm_nr_sargentos_efetivos_adidos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    btm_nr_pracas_efetivos_adidos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    btm_nr_civis_efetivos_adidos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    btm_nr_efetivos_adidos = btm_nr_oficiais_efetivos_adidos + btm_nr_sargentos_efetivos_adidos + btm_nr_pracas_efetivos_adidos + btm_nr_civis_efetivos_adidos

    btm_nr_oficiais_efetivos = btm_nr_oficiais_efetivos_organicos + btm_nr_oficiais_efetivos_nao_organicos + btm_nr_oficiais_efetivos_adidos
    btm_nr_sargentos_efetivos = btm_nr_sargentos_efetivos_organicos + btm_nr_sargentos_efetivos_nao_organicos + btm_nr_sargentos_efetivos_adidos
    btm_nr_pracas_efetivos = btm_nr_pracas_efetivos_organicos + btm_nr_pracas_efetivos_nao_organicos + btm_nr_pracas_efetivos_adidos
    btm_nr_civis_efetivos = btm_nr_civis_efetivos_organicos + btm_nr_civis_efetivos_nao_organicos + btm_nr_civis_efetivos_adidos
    btm_nr_efetivos = btm_nr_efetivos_organicos + btm_nr_efetivos_nao_organicos + btm_nr_efetivos_adidos

    if previsao:

        btm_nr_oficiais_efetivos_licenca_para_ferias = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_sargentos_efetivos_licenca_para_ferias = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_pracas_efetivos_licenca_para_ferias = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_civis_efetivos_licenca_para_ferias = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_efetivos_licenca_para_ferias = btm_nr_oficiais_efetivos_licenca_para_ferias + btm_nr_sargentos_efetivos_licenca_para_ferias + btm_nr_pracas_efetivos_licenca_para_ferias + btm_nr_civis_efetivos_licenca_para_ferias

        btm_nr_oficiais_efetivos_licenca_por_merito = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            ((Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L002") |
              Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L003")) &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_sargentos_efetivos_licenca_por_merito = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            ((Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L002") |
              Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L003")) &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_pracas_efetivos_licenca_por_merito = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            ((Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L002") |
              Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L003")) &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_civis_efetivos_licenca_por_merito = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            ((Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L002") |
              Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L003")) &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_efetivos_licenca_por_merito = btm_nr_oficiais_efetivos_licenca_por_merito + btm_nr_sargentos_efetivos_licenca_por_merito + btm_nr_pracas_efetivos_licenca_por_merito + btm_nr_civis_efetivos_licenca_por_merito

        btm_nr_oficiais_efetivos_licenca_junta_medica = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L004") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_sargentos_efetivos_licenca_junta_medica = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L004") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_pracas_efetivos_licenca_junta_medica = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L004") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_civis_efetivos_licenca_junta_medica = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L004") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_efetivos_licenca_junta_medica = btm_nr_oficiais_efetivos_licenca_junta_medica + btm_nr_sargentos_efetivos_licenca_junta_medica + btm_nr_pracas_efetivos_licenca_junta_medica + btm_nr_civis_efetivos_licenca_junta_medica

        btm_nr_oficiais_efetivos_licenca_falecimento_familiar = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L005") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_sargentos_efetivos_licenca_falecimento_familiar = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L005") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_pracas_efetivos_licenca_falecimento_familiar = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L005") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_civis_efetivos_licenca_falecimento_familiar = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L005") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_efetivos_licenca_falecimento_familiar = btm_nr_oficiais_efetivos_licenca_falecimento_familiar + btm_nr_sargentos_efetivos_licenca_falecimento_familiar + btm_nr_pracas_efetivos_licenca_falecimento_familiar + btm_nr_civis_efetivos_licenca_falecimento_familiar

        btm_nr_oficiais_efetivos_licenca_por_casamento = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L006") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_sargentos_efetivos_licenca_por_casamento = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L006") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_pracas_efetivos_licenca_por_casamento = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L006") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_civis_efetivos_licenca_por_casamento = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L006") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_efetivos_licenca_por_casamento = btm_nr_oficiais_efetivos_licenca_por_casamento + btm_nr_sargentos_efetivos_licenca_por_casamento + btm_nr_pracas_efetivos_licenca_por_casamento + btm_nr_civis_efetivos_licenca_por_casamento

        btm_nr_oficiais_efetivos_licenca_registada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L007") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_sargentos_efetivos_licenca_registada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L007") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_pracas_efetivos_licenca_registada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L007") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_civis_efetivos_licenca_registada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L007") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_efetivos_licenca_registada = btm_nr_oficiais_efetivos_licenca_registada + btm_nr_sargentos_efetivos_licenca_registada + btm_nr_pracas_efetivos_licenca_registada + btm_nr_civis_efetivos_licenca_registada

        btm_nr_oficiais_efetivos_licenca_protecao_parentalidade = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L008") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_sargentos_efetivos_licenca_protecao_parentalidade = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L008") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_pracas_efetivos_licenca_protecao_parentalidade = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L008") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_civis_efetivos_licenca_protecao_parentalidade = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L008") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_efetivos_licenca_protecao_parentalidade = btm_nr_oficiais_efetivos_licenca_protecao_parentalidade + btm_nr_sargentos_efetivos_licenca_protecao_parentalidade + btm_nr_pracas_efetivos_licenca_protecao_parentalidade + btm_nr_civis_efetivos_licenca_protecao_parentalidade

        btm_nr_oficiais_efetivos_licenca_motivo_transferencia = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L009") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_sargentos_efetivos_licenca_motivo_transferencia = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L009") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_pracas_efetivos_licenca_motivo_transferencia = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L009") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_civis_efetivos_licenca_motivo_transferencia = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L009") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_efetivos_licenca_motivo_transferencia = btm_nr_oficiais_efetivos_licenca_motivo_transferencia + btm_nr_sargentos_efetivos_licenca_motivo_transferencia + btm_nr_pracas_efetivos_licenca_motivo_transferencia + btm_nr_civis_efetivos_licenca_motivo_transferencia

        btm_nr_oficiais_efetivos_licenca_para_estudos = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L010") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_sargentos_efetivos_licenca_para_estudos = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L010") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_pracas_efetivos_licenca_para_estudos = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L010") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_civis_efetivos_licenca_para_estudos = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L010") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_efetivos_licenca_para_estudos = btm_nr_oficiais_efetivos_licenca_para_estudos + btm_nr_sargentos_efetivos_licenca_para_estudos + btm_nr_pracas_efetivos_licenca_para_estudos + btm_nr_civis_efetivos_licenca_para_estudos

        btm_nr_oficiais_efetivos_licenca_especial = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L011") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_sargentos_efetivos_licenca_especial = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L011") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_pracas_efetivos_licenca_especial = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L011") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_civis_efetivos_licenca_especial = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L011") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_efetivos_licenca_especial = btm_nr_oficiais_efetivos_licenca_especial + btm_nr_sargentos_efetivos_licenca_especial + btm_nr_pracas_efetivos_licenca_especial + btm_nr_civis_efetivos_licenca_especial

        btm_nr_oficiais_efetivos_licenca_ilimitada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L012") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_sargentos_efetivos_licenca_ilimitada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L012") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_pracas_efetivos_licenca_ilimitada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L012") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_civis_efetivos_licenca_ilimitada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L012") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_efetivos_licenca_ilimitada = btm_nr_oficiais_efetivos_licenca_ilimitada + btm_nr_sargentos_efetivos_licenca_ilimitada + btm_nr_pracas_efetivos_licenca_ilimitada + btm_nr_civis_efetivos_licenca_ilimitada

        btm_nr_oficiais_efetivos_licenca_outras = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L013") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_sargentos_efetivos_licenca_outras = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L013") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_pracas_efetivos_licenca_outras = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L013") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_civis_efetivos_licenca_outras = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L013") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_efetivos_licenca_outras = btm_nr_oficiais_efetivos_licenca_outras + btm_nr_sargentos_efetivos_licenca_outras + btm_nr_pracas_efetivos_licenca_outras + btm_nr_civis_efetivos_licenca_outras

        btm_nr_efetivos_licenca = btm_nr_efetivos_licenca_para_ferias + btm_nr_efetivos_licenca_por_merito + btm_nr_efetivos_licenca_junta_medica + btm_nr_efetivos_licenca_falecimento_familiar + btm_nr_efetivos_licenca_por_casamento + btm_nr_efetivos_licenca_registada + btm_nr_efetivos_licenca_protecao_parentalidade + btm_nr_efetivos_licenca_motivo_transferencia + btm_nr_efetivos_licenca_para_estudos + btm_nr_efetivos_licenca_especial + btm_nr_efetivos_licenca_ilimitada + btm_nr_efetivos_licenca_outras
        btm_nr_oficiais_efetivos_licenca = btm_nr_oficiais_efetivos_licenca_para_ferias + btm_nr_oficiais_efetivos_licenca_por_merito + btm_nr_oficiais_efetivos_licenca_junta_medica + btm_nr_oficiais_efetivos_licenca_falecimento_familiar + btm_nr_oficiais_efetivos_licenca_por_casamento + btm_nr_oficiais_efetivos_licenca_registada + btm_nr_oficiais_efetivos_licenca_protecao_parentalidade + btm_nr_oficiais_efetivos_licenca_motivo_transferencia + btm_nr_oficiais_efetivos_licenca_para_estudos + btm_nr_oficiais_efetivos_licenca_especial + btm_nr_oficiais_efetivos_licenca_ilimitada + btm_nr_oficiais_efetivos_licenca_outras
        btm_nr_sargentos_efetivos_licenca = btm_nr_sargentos_efetivos_licenca_para_ferias + btm_nr_sargentos_efetivos_licenca_por_merito + btm_nr_sargentos_efetivos_licenca_junta_medica + btm_nr_sargentos_efetivos_licenca_falecimento_familiar + btm_nr_sargentos_efetivos_licenca_por_casamento + btm_nr_sargentos_efetivos_licenca_registada + btm_nr_sargentos_efetivos_licenca_protecao_parentalidade + btm_nr_sargentos_efetivos_licenca_motivo_transferencia + btm_nr_sargentos_efetivos_licenca_para_estudos + btm_nr_sargentos_efetivos_licenca_especial + btm_nr_sargentos_efetivos_licenca_ilimitada + btm_nr_sargentos_efetivos_licenca_outras
        btm_nr_pracas_efetivos_licenca = btm_nr_pracas_efetivos_licenca_para_ferias + btm_nr_pracas_efetivos_licenca_por_merito + btm_nr_pracas_efetivos_licenca_junta_medica + btm_nr_pracas_efetivos_licenca_falecimento_familiar + btm_nr_pracas_efetivos_licenca_por_casamento + btm_nr_pracas_efetivos_licenca_registada + btm_nr_pracas_efetivos_licenca_protecao_parentalidade + btm_nr_pracas_efetivos_licenca_motivo_transferencia + btm_nr_pracas_efetivos_licenca_para_estudos + btm_nr_pracas_efetivos_licenca_especial + btm_nr_pracas_efetivos_licenca_ilimitada + btm_nr_pracas_efetivos_licenca_outras
        btm_nr_civis_efetivos_licenca = btm_nr_civis_efetivos_licenca_para_ferias + btm_nr_civis_efetivos_licenca_por_merito + btm_nr_civis_efetivos_licenca_junta_medica + btm_nr_civis_efetivos_licenca_falecimento_familiar + btm_nr_civis_efetivos_licenca_por_casamento + btm_nr_civis_efetivos_licenca_registada + btm_nr_civis_efetivos_licenca_protecao_parentalidade + btm_nr_civis_efetivos_licenca_motivo_transferencia + btm_nr_civis_efetivos_licenca_para_estudos + btm_nr_civis_efetivos_licenca_especial + btm_nr_civis_efetivos_licenca_ilimitada + btm_nr_civis_efetivos_licenca_outras
    else:
        btm_nr_oficiais_efetivos_licenca_para_ferias = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
             Q(user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_sargentos_efetivos_licenca_para_ferias = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
             Q(user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_pracas_efetivos_licenca_para_ferias = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
             Q(user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_civis_efetivos_licenca_para_ferias = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
             Q(user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_efetivos_licenca_para_ferias = btm_nr_oficiais_efetivos_licenca_para_ferias + btm_nr_sargentos_efetivos_licenca_para_ferias + btm_nr_pracas_efetivos_licenca_para_ferias + btm_nr_civis_efetivos_licenca_para_ferias

        btm_nr_oficiais_efetivos_licenca_por_merito = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            ((Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L002") |
              Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L003")) &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True) &
             Q(user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_sargentos_efetivos_licenca_por_merito = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            ((Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L002") |
              Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L003")) &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_pracas_efetivos_licenca_por_merito = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            ((Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L002") |
              Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L003")) &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_civis_efetivos_licenca_por_merito = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            ((Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L002") |
              Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L003")) &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_efetivos_licenca_por_merito = btm_nr_oficiais_efetivos_licenca_por_merito + btm_nr_sargentos_efetivos_licenca_por_merito + btm_nr_pracas_efetivos_licenca_por_merito + btm_nr_civis_efetivos_licenca_por_merito

        btm_nr_oficiais_efetivos_licenca_junta_medica = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L004") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_sargentos_efetivos_licenca_junta_medica = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L004") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_pracas_efetivos_licenca_junta_medica = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L004") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_civis_efetivos_licenca_junta_medica = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L004") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_efetivos_licenca_junta_medica = btm_nr_oficiais_efetivos_licenca_junta_medica + btm_nr_sargentos_efetivos_licenca_junta_medica + btm_nr_pracas_efetivos_licenca_junta_medica + btm_nr_civis_efetivos_licenca_junta_medica

        btm_nr_oficiais_efetivos_licenca_falecimento_familiar = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L005") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_sargentos_efetivos_licenca_falecimento_familiar = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L005") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_pracas_efetivos_licenca_falecimento_familiar = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L005") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_civis_efetivos_licenca_falecimento_familiar = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L005") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_efetivos_licenca_falecimento_familiar = btm_nr_oficiais_efetivos_licenca_falecimento_familiar + btm_nr_sargentos_efetivos_licenca_falecimento_familiar + btm_nr_pracas_efetivos_licenca_falecimento_familiar + btm_nr_civis_efetivos_licenca_falecimento_familiar

        btm_nr_oficiais_efetivos_licenca_por_casamento = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L006") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_sargentos_efetivos_licenca_por_casamento = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L006") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_pracas_efetivos_licenca_por_casamento = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L006") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_civis_efetivos_licenca_por_casamento = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L006") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_efetivos_licenca_por_casamento = btm_nr_oficiais_efetivos_licenca_por_casamento + btm_nr_sargentos_efetivos_licenca_por_casamento + btm_nr_pracas_efetivos_licenca_por_casamento + btm_nr_civis_efetivos_licenca_por_casamento

        btm_nr_oficiais_efetivos_licenca_registada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L007") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_sargentos_efetivos_licenca_registada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L007") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_pracas_efetivos_licenca_registada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L007") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_civis_efetivos_licenca_registada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L007") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_efetivos_licenca_registada = btm_nr_oficiais_efetivos_licenca_registada + btm_nr_sargentos_efetivos_licenca_registada + btm_nr_pracas_efetivos_licenca_registada + btm_nr_civis_efetivos_licenca_registada

        btm_nr_oficiais_efetivos_licenca_protecao_parentalidade = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L008") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_sargentos_efetivos_licenca_protecao_parentalidade = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L008") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_pracas_efetivos_licenca_protecao_parentalidade = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L008") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_civis_efetivos_licenca_protecao_parentalidade = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L008") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_efetivos_licenca_protecao_parentalidade = btm_nr_oficiais_efetivos_licenca_protecao_parentalidade + btm_nr_sargentos_efetivos_licenca_protecao_parentalidade + btm_nr_pracas_efetivos_licenca_protecao_parentalidade + btm_nr_civis_efetivos_licenca_protecao_parentalidade

        btm_nr_oficiais_efetivos_licenca_motivo_transferencia = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L009") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_sargentos_efetivos_licenca_motivo_transferencia = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L009") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_pracas_efetivos_licenca_motivo_transferencia = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L009") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_civis_efetivos_licenca_motivo_transferencia = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L009") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_efetivos_licenca_motivo_transferencia = btm_nr_oficiais_efetivos_licenca_motivo_transferencia + btm_nr_sargentos_efetivos_licenca_motivo_transferencia + btm_nr_pracas_efetivos_licenca_motivo_transferencia + btm_nr_civis_efetivos_licenca_motivo_transferencia

        btm_nr_oficiais_efetivos_licenca_para_estudos = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L010") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_sargentos_efetivos_licenca_para_estudos = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L010") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_pracas_efetivos_licenca_para_estudos = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L010") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_civis_efetivos_licenca_para_estudos = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L010") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_efetivos_licenca_para_estudos = btm_nr_oficiais_efetivos_licenca_para_estudos + btm_nr_sargentos_efetivos_licenca_para_estudos + btm_nr_pracas_efetivos_licenca_para_estudos + btm_nr_civis_efetivos_licenca_para_estudos

        btm_nr_oficiais_efetivos_licenca_especial = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L011") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_sargentos_efetivos_licenca_especial = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L011") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_pracas_efetivos_licenca_especial = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L011") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_civis_efetivos_licenca_especial = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L011") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_efetivos_licenca_especial = btm_nr_oficiais_efetivos_licenca_especial + btm_nr_sargentos_efetivos_licenca_especial + btm_nr_pracas_efetivos_licenca_especial + btm_nr_civis_efetivos_licenca_especial

        btm_nr_oficiais_efetivos_licenca_ilimitada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L012") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_sargentos_efetivos_licenca_ilimitada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L012") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_pracas_efetivos_licenca_ilimitada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L012") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_civis_efetivos_licenca_ilimitada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L012") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_efetivos_licenca_ilimitada = btm_nr_oficiais_efetivos_licenca_ilimitada + btm_nr_sargentos_efetivos_licenca_ilimitada + btm_nr_pracas_efetivos_licenca_ilimitada + btm_nr_civis_efetivos_licenca_ilimitada

        btm_nr_oficiais_efetivos_licenca_outras = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L013") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_sargentos_efetivos_licenca_outras = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L013") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_pracas_efetivos_licenca_outras = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L013") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_civis_efetivos_licenca_outras = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L013") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        btm_nr_efetivos_licenca_outras = btm_nr_oficiais_efetivos_licenca_outras + btm_nr_sargentos_efetivos_licenca_outras + btm_nr_pracas_efetivos_licenca_outras + btm_nr_civis_efetivos_licenca_outras

        btm_nr_efetivos_licenca = btm_nr_efetivos_licenca_para_ferias + btm_nr_efetivos_licenca_por_merito + btm_nr_efetivos_licenca_junta_medica + btm_nr_efetivos_licenca_falecimento_familiar + btm_nr_efetivos_licenca_por_casamento + btm_nr_efetivos_licenca_registada + btm_nr_efetivos_licenca_protecao_parentalidade + btm_nr_efetivos_licenca_motivo_transferencia + btm_nr_efetivos_licenca_para_estudos + btm_nr_efetivos_licenca_especial + btm_nr_efetivos_licenca_ilimitada + btm_nr_efetivos_licenca_outras
        btm_nr_oficiais_efetivos_licenca = btm_nr_oficiais_efetivos_licenca_para_ferias + btm_nr_oficiais_efetivos_licenca_por_merito + btm_nr_oficiais_efetivos_licenca_junta_medica + btm_nr_oficiais_efetivos_licenca_falecimento_familiar + btm_nr_oficiais_efetivos_licenca_por_casamento + btm_nr_oficiais_efetivos_licenca_registada + btm_nr_oficiais_efetivos_licenca_protecao_parentalidade + btm_nr_oficiais_efetivos_licenca_motivo_transferencia + btm_nr_oficiais_efetivos_licenca_para_estudos + btm_nr_oficiais_efetivos_licenca_especial + btm_nr_oficiais_efetivos_licenca_ilimitada + btm_nr_oficiais_efetivos_licenca_outras
        btm_nr_sargentos_efetivos_licenca = btm_nr_sargentos_efetivos_licenca_para_ferias + btm_nr_sargentos_efetivos_licenca_por_merito + btm_nr_sargentos_efetivos_licenca_junta_medica + btm_nr_sargentos_efetivos_licenca_falecimento_familiar + btm_nr_sargentos_efetivos_licenca_por_casamento + btm_nr_sargentos_efetivos_licenca_registada + btm_nr_sargentos_efetivos_licenca_protecao_parentalidade + btm_nr_sargentos_efetivos_licenca_motivo_transferencia + btm_nr_sargentos_efetivos_licenca_para_estudos + btm_nr_sargentos_efetivos_licenca_especial + btm_nr_sargentos_efetivos_licenca_ilimitada + btm_nr_sargentos_efetivos_licenca_outras
        btm_nr_pracas_efetivos_licenca = btm_nr_pracas_efetivos_licenca_para_ferias + btm_nr_pracas_efetivos_licenca_por_merito + btm_nr_pracas_efetivos_licenca_junta_medica + btm_nr_pracas_efetivos_licenca_falecimento_familiar + btm_nr_pracas_efetivos_licenca_por_casamento + btm_nr_pracas_efetivos_licenca_registada + btm_nr_pracas_efetivos_licenca_protecao_parentalidade + btm_nr_pracas_efetivos_licenca_motivo_transferencia + btm_nr_pracas_efetivos_licenca_para_estudos + btm_nr_pracas_efetivos_licenca_especial + btm_nr_pracas_efetivos_licenca_ilimitada + btm_nr_pracas_efetivos_licenca_outras
        btm_nr_civis_efetivos_licenca = btm_nr_civis_efetivos_licenca_para_ferias + btm_nr_civis_efetivos_licenca_por_merito + btm_nr_civis_efetivos_licenca_junta_medica + btm_nr_civis_efetivos_licenca_falecimento_familiar + btm_nr_civis_efetivos_licenca_por_casamento + btm_nr_civis_efetivos_licenca_registada + btm_nr_civis_efetivos_licenca_protecao_parentalidade + btm_nr_civis_efetivos_licenca_motivo_transferencia + btm_nr_civis_efetivos_licenca_para_estudos + btm_nr_civis_efetivos_licenca_especial + btm_nr_civis_efetivos_licenca_ilimitada + btm_nr_civis_efetivos_licenca_outras

    btm_nr_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_oficiais_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_sargentos_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_pracas_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_civis_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_efetivos_servico_externo = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Externo") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_oficiais_efetivos_servico_externo = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Externo") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_sargentos_efetivos_servico_externo = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Externo") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_pracas_efetivos_servico_externo = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Externo") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_civis_efetivos_servico_externo = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Externo") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_oficiais_efetivos_servico = btm_nr_oficiais_efetivos_servico_interno + btm_nr_oficiais_efetivos_servico_externo
    btm_nr_sargentos_efetivos_servico = btm_nr_sargentos_efetivos_servico_interno + btm_nr_sargentos_efetivos_servico_externo
    btm_nr_pracas_efetivos_servico = btm_nr_pracas_efetivos_servico_interno + btm_nr_pracas_efetivos_servico_externo
    btm_nr_civis_efetivos_servico = btm_nr_civis_efetivos_servico_interno + btm_nr_civis_efetivos_servico_externo
    btm_nr_efetivos_servico = btm_nr_oficiais_efetivos_servico + btm_nr_sargentos_efetivos_servico + btm_nr_pracas_efetivos_servico + btm_nr_civis_efetivos_servico

    btm_nr_oficiais_efetivos_dispensa = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DI01") |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DI02")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_sargentos_efetivos_dispensa = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DI01") |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DI02")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_pracas_efetivos_dispensa = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DI01") |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DI02")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_civis_efetivos_dispensa = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DI01") |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DI02")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_efetivos_dispensa = btm_nr_oficiais_efetivos_dispensa + btm_nr_sargentos_efetivos_dispensa + btm_nr_pracas_efetivos_dispensa + btm_nr_civis_efetivos_dispensa

    btm_nr_oficiais_efetivos_diligencia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_sargentos_efetivos_diligencia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_pracas_efetivos_diligencia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_civis_efetivos_diligencia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_oficiais_efetivos_diligencia_fnd = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_sargentos_efetivos_diligencia_fnd = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_pracas_efetivos_diligencia_fnd = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_civis_efetivos_diligencia_fnd = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_oficiais_efetivos_diligencia_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_sargentos_efetivos_diligencia_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_pracas_efetivos_diligencia_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_civis_efetivos_diligencia_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_oficiais_efetivos_diligencia_outras = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_sargentos_efetivos_diligencia_outras = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_pracas_efetivos_diligencia_outras = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_civis_efetivos_diligencia_outras = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_efetivos_diligencia_fnd = btm_nr_oficiais_efetivos_diligencia_fnd + btm_nr_sargentos_efetivos_diligencia_fnd + btm_nr_pracas_efetivos_diligencia_fnd + btm_nr_civis_efetivos_diligencia_fnd
    btm_nr_efetivos_diligencia_curso_estagio = btm_nr_oficiais_efetivos_diligencia_curso_estagio + btm_nr_sargentos_efetivos_diligencia_curso_estagio + btm_nr_pracas_efetivos_diligencia_curso_estagio + btm_nr_civis_efetivos_diligencia_curso_estagio
    btm_nr_efetivos_diligencia_outras = btm_nr_oficiais_efetivos_diligencia_outras + btm_nr_sargentos_efetivos_diligencia_outras + btm_nr_pracas_efetivos_diligencia_outras + btm_nr_civis_efetivos_diligencia_outras
    btm_nr_efetivos_diligencia = btm_nr_oficiais_efetivos_diligencia + btm_nr_sargentos_efetivos_diligencia + btm_nr_pracas_efetivos_diligencia + btm_nr_civis_efetivos_diligencia

    btm_nr_oficiais_efetivos_guia_marcha = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="GM01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_sargentos_efetivos_guia_marcha = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="GM01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_pracas_efetivos_guia_marcha = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="GM01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_civis_efetivos_guia_marcha = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="GM01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_efetivos_guia_marcha = btm_nr_oficiais_efetivos_guia_marcha + btm_nr_sargentos_efetivos_guia_marcha + btm_nr_pracas_efetivos_guia_marcha + btm_nr_civis_efetivos_guia_marcha

    btm_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_efetivos_curso_estagio = btm_nr_oficiais_efetivos_curso_estagio + btm_nr_sargentos_efetivos_curso_estagio + btm_nr_pracas_efetivos_curso_estagio + btm_nr_civis_efetivos_curso_estagio

    btm_nr_oficiais_efetivos_convalescenca_domicilio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_sargentos_efetivos_convalescenca_domicilio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_pracas_efetivos_convalescenca_domicilio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_civis_efetivos_convalescenca_domicilio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_oficiais_efetivos_convalescenca_unidade = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_sargentos_efetivos_convalescenca_unidade = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_pracas_efetivos_convalescenca_unidade = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_civis_efetivos_convalescenca_unidade = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_efetivos_convalescenca_domicilio = btm_nr_oficiais_efetivos_convalescenca_domicilio + btm_nr_sargentos_efetivos_convalescenca_domicilio + btm_nr_pracas_efetivos_convalescenca_domicilio + btm_nr_civis_efetivos_convalescenca_domicilio
    btm_nr_efetivos_convalescenca_unidade = btm_nr_oficiais_efetivos_convalescenca_unidade + btm_nr_sargentos_efetivos_convalescenca_unidade + btm_nr_pracas_efetivos_convalescenca_unidade + btm_nr_civis_efetivos_convalescenca_unidade
    btm_nr_oficiais_efetivos_convalescenca = btm_nr_oficiais_efetivos_convalescenca_domicilio + btm_nr_oficiais_efetivos_convalescenca_unidade
    btm_nr_sargentos_efetivos_convalescenca = btm_nr_sargentos_efetivos_convalescenca_domicilio + btm_nr_sargentos_efetivos_convalescenca_unidade
    btm_nr_pracas_efetivos_convalescenca = btm_nr_pracas_efetivos_convalescenca_domicilio + btm_nr_pracas_efetivos_convalescenca_unidade
    btm_nr_civis_efetivos_convalescenca = btm_nr_civis_efetivos_convalescenca_domicilio + btm_nr_civis_efetivos_convalescenca_unidade
    btm_nr_efetivos_convalescenca = btm_nr_efetivos_convalescenca_domicilio + btm_nr_efetivos_convalescenca_unidade

    btm_nr_oficiais_efetivos_consulta_externa = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CEX01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_sargentos_efetivos_consulta_externa = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CEX01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_pracas_efetivos_consulta_externa = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CEX01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_civis_efetivos_consulta_externa = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CEX01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_efetivos_consulta_externa = btm_nr_oficiais_efetivos_consulta_externa + btm_nr_sargentos_efetivos_consulta_externa + btm_nr_pracas_efetivos_consulta_externa + btm_nr_civis_efetivos_consulta_externa

    btm_nr_oficiais_efetivos_baixa_hospitalar = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_sargentos_efetivos_baixa_hospitalar = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_pracas_efetivos_baixa_hospitalar = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_civis_efetivos_baixa_hospitalar = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_efetivos_baixa_hospitalar = btm_nr_oficiais_efetivos_baixa_hospitalar + btm_nr_sargentos_efetivos_baixa_hospitalar + btm_nr_pracas_efetivos_baixa_hospitalar + btm_nr_civis_efetivos_baixa_hospitalar

    btm_nr_oficiais_efetivos_cit = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_sargentos_efetivos_cit = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_pracas_efetivos_cit = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_civis_efetivos_cit = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_efetivos_cit = btm_nr_oficiais_efetivos_cit + btm_nr_sargentos_efetivos_cit + btm_nr_pracas_efetivos_cit + btm_nr_civis_efetivos_cit

    btm_nr_oficiais_efetivos_ausente_sl = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="ASL01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_sargentos_efetivos_ausente_sl = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="ASL01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_pracas_efetivos_ausente_sl = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="ASL01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_civis_efetivos_ausente_sl = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="ASL01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_efetivos_ausente_sl = btm_nr_oficiais_efetivos_ausente_sl + btm_nr_sargentos_efetivos_ausente_sl + btm_nr_pracas_efetivos_ausente_sl + btm_nr_civis_efetivos_ausente_sl

    btm_nr_oficiais_efetivos_preso_detido = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="PRDT") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_sargentos_efetivos_preso_detido = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="PRDT") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_pracas_efetivos_preso_detido = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="PRDT") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_civis_efetivos_preso_detido = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="PRDT") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    btm_nr_efetivos_preso_detido = btm_nr_oficiais_efetivos_preso_detido + btm_nr_sargentos_efetivos_preso_detido + btm_nr_pracas_efetivos_preso_detido + btm_nr_civis_efetivos_preso_detido

    btm_nr_efetivos_ausentes_oficiais = btm_nr_oficiais_efetivos_servico_externo + btm_nr_oficiais_efetivos_licenca + btm_nr_oficiais_efetivos_dispensa + btm_nr_oficiais_efetivos_diligencia + btm_nr_oficiais_efetivos_guia_marcha + btm_nr_oficiais_efetivos_convalescenca_domicilio + btm_nr_oficiais_efetivos_consulta_externa + btm_nr_oficiais_efetivos_baixa_hospitalar + btm_nr_oficiais_efetivos_cit + btm_nr_oficiais_efetivos_ausente_sl
    btm_nr_efetivos_ausentes_sargentos = btm_nr_sargentos_efetivos_servico_externo + btm_nr_sargentos_efetivos_licenca + btm_nr_sargentos_efetivos_dispensa + btm_nr_sargentos_efetivos_diligencia + btm_nr_sargentos_efetivos_guia_marcha + btm_nr_sargentos_efetivos_convalescenca_domicilio + btm_nr_sargentos_efetivos_consulta_externa + btm_nr_sargentos_efetivos_baixa_hospitalar + btm_nr_sargentos_efetivos_cit + btm_nr_sargentos_efetivos_ausente_sl
    btm_nr_efetivos_ausentes_pracas = btm_nr_pracas_efetivos_servico_externo + btm_nr_pracas_efetivos_licenca + btm_nr_pracas_efetivos_dispensa + btm_nr_pracas_efetivos_diligencia + btm_nr_pracas_efetivos_guia_marcha + btm_nr_pracas_efetivos_convalescenca_domicilio + btm_nr_pracas_efetivos_consulta_externa + btm_nr_pracas_efetivos_baixa_hospitalar + btm_nr_pracas_efetivos_cit + btm_nr_pracas_efetivos_ausente_sl
    btm_nr_efetivos_ausentes_civis = btm_nr_civis_efetivos_servico_externo + btm_nr_civis_efetivos_licenca + btm_nr_civis_efetivos_dispensa + btm_nr_civis_efetivos_diligencia + btm_nr_civis_efetivos_guia_marcha + btm_nr_civis_efetivos_convalescenca_domicilio + btm_nr_civis_efetivos_consulta_externa + btm_nr_civis_efetivos_baixa_hospitalar + btm_nr_civis_efetivos_cit + btm_nr_civis_efetivos_ausente_sl
    btm_nr_efetivos_ausentes = btm_nr_efetivos_ausentes_oficiais + btm_nr_efetivos_ausentes_sargentos + btm_nr_efetivos_ausentes_pracas + btm_nr_efetivos_ausentes_civis

    btm_nr_efetivos_presentes = btm_nr_efetivos - btm_nr_efetivos_ausentes
    btm_nr_oficiais_efetivos_presentes = btm_nr_oficiais_efetivos - btm_nr_efetivos_ausentes_oficiais
    btm_nr_sargentos_efetivos_presentes = btm_nr_sargentos_efetivos - btm_nr_efetivos_ausentes_sargentos
    btm_nr_pracas_efetivos_presentes = btm_nr_pracas_efetivos - btm_nr_efetivos_ausentes_pracas
    btm_nr_civis_efetivos_presentes = btm_nr_civis_efetivos - btm_nr_efetivos_ausentes_civis

    btm_nr_efetivos_presentes_disponiveis = btm_nr_efetivos_presentes - btm_nr_efetivos_preso_detido - btm_nr_efetivos_convalescenca_unidade - btm_nr_efetivos_curso_estagio - btm_nr_efetivos_servico_interno
    btm_nr_oficiais_efetivos_presentes_disponiveis = btm_nr_oficiais_efetivos_presentes - btm_nr_oficiais_efetivos_preso_detido - btm_nr_oficiais_efetivos_convalescenca_unidade - btm_nr_oficiais_efetivos_curso_estagio - btm_nr_oficiais_efetivos_servico_interno
    btm_nr_sargentos_efetivos_presentes_disponiveis = btm_nr_sargentos_efetivos_presentes - btm_nr_sargentos_efetivos_preso_detido - btm_nr_sargentos_efetivos_convalescenca_unidade - btm_nr_sargentos_efetivos_curso_estagio - btm_nr_sargentos_efetivos_servico_interno
    btm_nr_pracas_efetivos_presentes_disponiveis = btm_nr_pracas_efetivos_presentes - btm_nr_pracas_efetivos_preso_detido - btm_nr_pracas_efetivos_convalescenca_unidade - btm_nr_pracas_efetivos_curso_estagio - btm_nr_pracas_efetivos_servico_interno
    btm_nr_civis_efetivos_presentes_disponiveis = btm_nr_civis_efetivos_presentes - btm_nr_civis_efetivos_preso_detido - btm_nr_civis_efetivos_convalescenca_unidade - btm_nr_civis_efetivos_curso_estagio - btm_nr_civis_efetivos_servico_interno

    btm_nr_efetivos_presentes_indisponiveis = btm_nr_efetivos_preso_detido + btm_nr_efetivos_convalescenca_unidade + btm_nr_efetivos_curso_estagio + btm_nr_efetivos_servico_interno
    btm_nr_oficiais_efetivos_presentes_indisponiveis = btm_nr_oficiais_efetivos_preso_detido + btm_nr_oficiais_efetivos_convalescenca_unidade + btm_nr_oficiais_efetivos_curso_estagio + btm_nr_oficiais_efetivos_servico_interno
    btm_nr_sargentos_efetivos_presentes_indisponiveis = btm_nr_sargentos_efetivos_preso_detido + btm_nr_sargentos_efetivos_convalescenca_unidade + btm_nr_sargentos_efetivos_curso_estagio + btm_nr_sargentos_efetivos_servico_interno
    btm_nr_pracas_efetivos_presentes_indisponiveis = btm_nr_pracas_efetivos_preso_detido + btm_nr_pracas_efetivos_convalescenca_unidade + btm_nr_pracas_efetivos_curso_estagio + btm_nr_pracas_efetivos_servico_interno
    btm_nr_civis_efetivos_presentes_indisponiveis = btm_nr_civis_efetivos_preso_detido + btm_nr_civis_efetivos_convalescenca_unidade + btm_nr_civis_efetivos_curso_estagio + btm_nr_civis_efetivos_servico_interno

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'form': form,
        'lembretes': lembretes,
        'data_convertida': data_convertida,

        'pessoas_vinculadas': pessoas_vinculadas,

        'aniversariantes': aniversariantes,

        # Mapa Diário
        "hoje_md": hoje_md,
        "anexo_licencas": anexo_licencas,
        "anexo_cit": anexo_cit,
        "inicio": inicio,
        "apresentacao": apresentacao,
        "data_convertida_dezembro": data_convertida_dezembro,

        # LICENÇAS

        # LICENÇAS - Artigo referidos a toque de ordem do dia útil anterior
        # Início
        "btm_lancamento_os_licencas_inicio_to_dia_util_anterior_feriado": btm_lancamento_os_licencas_inicio_to_dia_util_anterior_feriado,
        "btm_lancamento_os_licencas_inicio_to_dia_util_anterior": btm_lancamento_os_licencas_inicio_to_dia_util_anterior,
        "btm_lancamento_os_licencas_inicio_to_dia_util_anterior_sexta_feira": btm_lancamento_os_licencas_inicio_to_dia_util_anterior_sexta_feira,
        "btm_lancamento_os_licencas_inicio_to_dia_util_anterior_quinta_e_sexta_feira_feriado": btm_lancamento_os_licencas_inicio_to_dia_util_anterior_quinta_e_sexta_feira_feriado,
        # Apresentação
        "btm_lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao": btm_lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao,
        # - Início - Continuação de Licença
        "btm_lancamento_os_licencas_inicio_to_dia_util_anterior_continuacao": btm_lancamento_os_licencas_inicio_to_dia_util_anterior_continuacao,
        # Apresentação - Continuação de Licença
        "btm_lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao_continuacao": btm_lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao_continuacao,

        # LICENÇAS - Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)
        # Início
        "btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_inicio": btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_inicio,
        # Apresentação
        "btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao": btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao,

        # LICENÇAS - Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)
        # Início
        "btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos": btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos,
        "btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_feriado": btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_feriado,
        "btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sexta_feira": btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_sexta_feira,
        "btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_quinta_e_sexta_feira_feriado": btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_quinta_e_sexta_feira_feriado,
        # Apresentação
        "btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao": btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao,
        "btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_feira": btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_feira,
        "btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_sexta_feriado": btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_sexta_feriado,
        "btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_dia_anterior_feriado": btm_lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_dia_anterior_feriado,

        # CIT
        # Início
        "btm_lancamento_os_cit_inicio_segunda_feira": btm_lancamento_os_cit_inicio_segunda_feira,
        "btm_lancamento_os_cit_inicio_sexta_feira_ou_segunda_feira_feriado": btm_lancamento_os_cit_inicio_sexta_feira_ou_segunda_feira_feriado,
        "btm_lancamento_os_cit_inicio_normal": btm_lancamento_os_cit_inicio_normal,
        "btm_lancamento_os_cit_inicio_dia_anterior_feriado": btm_lancamento_os_cit_inicio_dia_anterior_feriado,
        # Apresentação
        "btm_lancamento_os_cit_apresentacao": btm_lancamento_os_cit_apresentacao,
        "btm_lancamento_os_cit_apresentacao_segunda_feira": btm_lancamento_os_cit_apresentacao_segunda_feira,
        "btm_lancamento_os_cit_apresentacao_segunda_sexta_feriado": btm_lancamento_os_cit_apresentacao_segunda_sexta_feriado,
        "btm_lancamento_os_cit_apresentacao_dia_anterior_feriado": btm_lancamento_os_cit_apresentacao_dia_anterior_feriado,

        # BAIXA HOSPITALAR
        # Início
        "btm_lancamento_os_baixa_hospitalar_inicio": btm_lancamento_os_baixa_hospitalar_inicio,
        # Apresentação
        "btm_lancamento_os_baixa_hospitalar_apresentacao": btm_lancamento_os_baixa_hospitalar_apresentacao,

        "dia_feriado": dia_feriado,
        "dia_anterior_feriado": dia_anterior_feriado,
        "dia_posterior_feriado": dia_posterior_feriado,
        "fim_de_semana": fim_de_semana,

        "segunda_feira_normal": segunda_feira_normal,
        "terca_feira_normal": terca_feira_normal,
        "quarta_feira_normal": quarta_feira_normal,
        "quinta_feira_normal": quinta_feira_normal,
        "sexta_feira_normal": sexta_feira_normal,

        "segunda_feira_e_sexta_feira_foi_feriado": segunda_feira_e_sexta_feira_foi_feriado,
        "terca_feira_e_segunda_feira_foi_feriado": terca_feira_e_segunda_feira_foi_feriado,
        "quarta_feira_e_terca_feira_foi_feriado": quarta_feira_e_terca_feira_foi_feriado,
        "quinta_feira_e_quarta_feira_foi_feriado": quinta_feira_e_quarta_feira_foi_feriado,
        "sexta_feira_e_quinta_feira_foi_feriado": sexta_feira_e_quinta_feira_foi_feriado,

        "sexta_feira_e_segunda_feira_e_feriado": sexta_feira_e_segunda_feira_e_feriado,

        # Previsão Semanal
        'pessoas_vinculadas_previsao_semanal': pessoas_vinculadas_previsao_semanal,
        'check_seg': check_seg,
        'check_ter': check_ter,
        'check_qua': check_qua,
        'check_qui': check_qui,
        'check_sex': check_sex,
        'check_sab': check_sab,
        'check_dom': check_dom,
        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,
        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,
        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

        # Dashboard

        "gestao_contratual": gestao_contratual,
        "btm_nr_efetivos": btm_nr_efetivos,
        "btm_nr_efetivos_organicos": btm_nr_efetivos_organicos,
        "btm_nr_efetivos_nao_organicos": btm_nr_efetivos_nao_organicos,
        "btm_nr_efetivos_adidos": btm_nr_efetivos_adidos,
        "btm_nr_efetivos_presentes": btm_nr_efetivos_presentes,
        "btm_nr_efetivos_presentes_disponiveis": btm_nr_efetivos_presentes_disponiveis,
        "btm_nr_efetivos_presentes_indisponiveis": btm_nr_efetivos_presentes_indisponiveis,
        "btm_nr_efetivos_ausentes": btm_nr_efetivos_ausentes,
        "btm_nr_efetivos_ausentes_oficiais": btm_nr_efetivos_ausentes_oficiais,
        "btm_nr_efetivos_ausentes_sargentos": btm_nr_efetivos_ausentes_sargentos,
        "btm_nr_efetivos_ausentes_pracas": btm_nr_efetivos_ausentes_pracas,
        "btm_nr_efetivos_ausentes_civis": btm_nr_efetivos_ausentes_civis,
        "btm_nr_oficiais_efetivos": btm_nr_oficiais_efetivos,
        "btm_nr_oficiais_efetivos_organicos": btm_nr_oficiais_efetivos_organicos,
        "btm_nr_oficiais_efetivos_nao_organicos": btm_nr_oficiais_efetivos_nao_organicos,
        "btm_nr_oficiais_efetivos_adidos": btm_nr_oficiais_efetivos_adidos,
        "btm_nr_oficiais_efetivos_presentes": btm_nr_oficiais_efetivos_presentes,
        "btm_nr_oficiais_efetivos_presentes_disponiveis": btm_nr_oficiais_efetivos_presentes_disponiveis,
        "btm_nr_oficiais_efetivos_presentes_indisponiveis": btm_nr_oficiais_efetivos_presentes_indisponiveis,
        "btm_nr_sargentos_efetivos": btm_nr_sargentos_efetivos,
        "btm_nr_sargentos_efetivos_organicos": btm_nr_sargentos_efetivos_organicos,
        "btm_nr_sargentos_efetivos_nao_organicos": btm_nr_sargentos_efetivos_nao_organicos,
        "btm_nr_sargentos_efetivos_adidos": btm_nr_sargentos_efetivos_adidos,
        "btm_nr_sargentos_efetivos_presentes": btm_nr_sargentos_efetivos_presentes,
        "btm_nr_sargentos_efetivos_presentes_disponiveis": btm_nr_sargentos_efetivos_presentes_disponiveis,
        "btm_nr_sargentos_efetivos_presentes_indisponiveis": btm_nr_sargentos_efetivos_presentes_indisponiveis,
        "btm_nr_pracas_efetivos": btm_nr_pracas_efetivos,
        "btm_nr_pracas_efetivos_organicos": btm_nr_pracas_efetivos_organicos,
        "btm_nr_pracas_efetivos_nao_organicos": btm_nr_pracas_efetivos_nao_organicos,
        "btm_nr_pracas_efetivos_adidos": btm_nr_pracas_efetivos_adidos,
        "btm_nr_pracas_efetivos_presentes": btm_nr_pracas_efetivos_presentes,
        "btm_nr_pracas_efetivos_presentes_disponiveis": btm_nr_pracas_efetivos_presentes_disponiveis,
        "btm_nr_pracas_efetivos_presentes_indisponiveis": btm_nr_pracas_efetivos_presentes_indisponiveis,
        "btm_nr_civis_efetivos": btm_nr_civis_efetivos,
        "btm_nr_civis_efetivos_organicos": btm_nr_civis_efetivos_organicos,
        "btm_nr_civis_efetivos_nao_organicos": btm_nr_civis_efetivos_nao_organicos,
        "btm_nr_civis_efetivos_adidos": btm_nr_civis_efetivos_adidos,
        "btm_nr_civis_efetivos_presentes": btm_nr_civis_efetivos_presentes,
        "btm_nr_civis_efetivos_presentes_disponiveis": btm_nr_civis_efetivos_presentes_disponiveis,
        "btm_nr_civis_efetivos_presentes_indisponiveis": btm_nr_civis_efetivos_presentes_indisponiveis,
        "btm_nr_efetivos_servico": btm_nr_efetivos_servico,
        "btm_nr_oficiais_efetivos_servico": btm_nr_oficiais_efetivos_servico,
        "btm_nr_sargentos_efetivos_servico": btm_nr_sargentos_efetivos_servico,
        "btm_nr_pracas_efetivos_servico": btm_nr_pracas_efetivos_servico,
        "btm_nr_civis_efetivos_servico": btm_nr_civis_efetivos_servico,
        "btm_nr_efetivos_servico_interno": btm_nr_efetivos_servico_interno,
        "btm_nr_oficiais_efetivos_servico_interno": btm_nr_oficiais_efetivos_servico_interno,
        "btm_nr_sargentos_efetivos_servico_interno": btm_nr_sargentos_efetivos_servico_interno,
        "btm_nr_pracas_efetivos_servico_interno": btm_nr_pracas_efetivos_servico_interno,
        "btm_nr_civis_efetivos_servico_interno": btm_nr_civis_efetivos_servico_interno,
        "btm_nr_efetivos_servico_externo": btm_nr_efetivos_servico_externo,
        "btm_nr_oficiais_efetivos_servico_externo": btm_nr_oficiais_efetivos_servico_externo,
        "btm_nr_sargentos_efetivos_servico_externo": btm_nr_sargentos_efetivos_servico_externo,
        "btm_nr_pracas_efetivos_servico_externo": btm_nr_pracas_efetivos_servico_externo,
        "btm_nr_civis_efetivos_servico_externo": btm_nr_civis_efetivos_servico_externo,
        "btm_nr_efetivos_licenca": btm_nr_efetivos_licenca,
        "btm_nr_oficiais_efetivos_licenca": btm_nr_oficiais_efetivos_licenca,
        "btm_nr_sargentos_efetivos_licenca": btm_nr_sargentos_efetivos_licenca,
        "btm_nr_pracas_efetivos_licenca": btm_nr_pracas_efetivos_licenca,
        "btm_nr_civis_efetivos_licenca": btm_nr_civis_efetivos_licenca,
        "btm_nr_efetivos_licenca_para_ferias": btm_nr_efetivos_licenca_para_ferias,
        "btm_nr_oficiais_efetivos_licenca_para_ferias": btm_nr_oficiais_efetivos_licenca_para_ferias,
        "btm_nr_sargentos_efetivos_licenca_para_ferias": btm_nr_sargentos_efetivos_licenca_para_ferias,
        "btm_nr_pracas_efetivos_licenca_para_ferias": btm_nr_pracas_efetivos_licenca_para_ferias,
        "btm_nr_civis_efetivos_licenca_para_ferias": btm_nr_civis_efetivos_licenca_para_ferias,
        "btm_nr_efetivos_licenca_por_merito": btm_nr_efetivos_licenca_por_merito,
        "btm_nr_oficiais_efetivos_licenca_por_merito": btm_nr_oficiais_efetivos_licenca_por_merito,
        "btm_nr_sargentos_efetivos_licenca_por_merito": btm_nr_sargentos_efetivos_licenca_por_merito,
        "btm_nr_pracas_efetivos_licenca_por_merito": btm_nr_pracas_efetivos_licenca_por_merito,
        "btm_nr_civis_efetivos_licenca_por_merito": btm_nr_civis_efetivos_licenca_por_merito,
        "btm_nr_efetivos_licenca_junta_medica": btm_nr_efetivos_licenca_junta_medica,
        "btm_nr_oficiais_efetivos_licenca_junta_medica": btm_nr_oficiais_efetivos_licenca_junta_medica,
        "btm_nr_sargentos_efetivos_licenca_junta_medica": btm_nr_sargentos_efetivos_licenca_junta_medica,
        "btm_nr_pracas_efetivos_licenca_junta_medica": btm_nr_pracas_efetivos_licenca_junta_medica,
        "btm_nr_civis_efetivos_licenca_junta_medica": btm_nr_civis_efetivos_licenca_junta_medica,
        "btm_nr_efetivos_licenca_falecimento_familiar": btm_nr_efetivos_licenca_falecimento_familiar,
        "btm_nr_oficiais_efetivos_licenca_falecimento_familiar": btm_nr_oficiais_efetivos_licenca_falecimento_familiar,
        "btm_nr_sargentos_efetivos_licenca_falecimento_familiar": btm_nr_sargentos_efetivos_licenca_falecimento_familiar,
        "btm_nr_pracas_efetivos_licenca_falecimento_familiar": btm_nr_pracas_efetivos_licenca_falecimento_familiar,
        "btm_nr_civis_efetivos_licenca_falecimento_familiar": btm_nr_civis_efetivos_licenca_falecimento_familiar,
        "btm_nr_efetivos_licenca_por_casamento": btm_nr_efetivos_licenca_por_casamento,
        "btm_nr_oficiais_efetivos_licenca_por_casamento": btm_nr_oficiais_efetivos_licenca_por_casamento,
        "btm_nr_sargentos_efetivos_licenca_por_casamento": btm_nr_sargentos_efetivos_licenca_por_casamento,
        "btm_nr_pracas_efetivos_licenca_por_casamento": btm_nr_pracas_efetivos_licenca_por_casamento,
        "btm_nr_civis_efetivos_licenca_por_casamento": btm_nr_civis_efetivos_licenca_por_casamento,
        "btm_nr_efetivos_licenca_registada": btm_nr_efetivos_licenca_registada,
        "btm_nr_oficiais_efetivos_licenca_registada": btm_nr_oficiais_efetivos_licenca_registada,
        "btm_nr_sargentos_efetivos_licenca_registada": btm_nr_sargentos_efetivos_licenca_registada,
        "btm_nr_pracas_efetivos_licenca_registada": btm_nr_pracas_efetivos_licenca_registada,
        "btm_nr_civis_efetivos_licenca_registada": btm_nr_civis_efetivos_licenca_registada,
        "btm_nr_efetivos_licenca_protecao_parentalidade": btm_nr_efetivos_licenca_protecao_parentalidade,
        "btm_nr_oficiais_efetivos_licenca_protecao_parentalidade": btm_nr_oficiais_efetivos_licenca_protecao_parentalidade,
        "btm_nr_sargentos_efetivos_licenca_protecao_parentalidade": btm_nr_sargentos_efetivos_licenca_protecao_parentalidade,
        "btm_nr_pracas_efetivos_licenca_protecao_parentalidade": btm_nr_pracas_efetivos_licenca_protecao_parentalidade,
        "btm_nr_civis_efetivos_licenca_protecao_parentalidade": btm_nr_civis_efetivos_licenca_protecao_parentalidade,
        "btm_nr_efetivos_licenca_motivo_transferencia": btm_nr_efetivos_licenca_motivo_transferencia,
        "btm_nr_oficiais_efetivos_licenca_motivo_transferencia": btm_nr_oficiais_efetivos_licenca_motivo_transferencia,
        "btm_nr_sargentos_efetivos_licenca_motivo_transferencia": btm_nr_sargentos_efetivos_licenca_motivo_transferencia,
        "btm_nr_pracas_efetivos_licenca_motivo_transferencia": btm_nr_pracas_efetivos_licenca_motivo_transferencia,
        "btm_nr_civis_efetivos_licenca_motivo_transferencia": btm_nr_civis_efetivos_licenca_motivo_transferencia,
        "btm_nr_efetivos_licenca_para_estudos": btm_nr_efetivos_licenca_para_estudos,
        "btm_nr_oficiais_efetivos_licenca_para_estudos": btm_nr_oficiais_efetivos_licenca_para_estudos,
        "btm_nr_sargentos_efetivos_licenca_para_estudos": btm_nr_sargentos_efetivos_licenca_para_estudos,
        "btm_nr_pracas_efetivos_licenca_para_estudos": btm_nr_pracas_efetivos_licenca_para_estudos,
        "btm_nr_civis_efetivos_licenca_para_estudos": btm_nr_civis_efetivos_licenca_para_estudos,
        "btm_nr_efetivos_licenca_especial": btm_nr_efetivos_licenca_especial,
        "btm_nr_oficiais_efetivos_licenca_especial": btm_nr_oficiais_efetivos_licenca_especial,
        "btm_nr_sargentos_efetivos_licenca_especial": btm_nr_sargentos_efetivos_licenca_especial,
        "btm_nr_pracas_efetivos_licenca_especial": btm_nr_pracas_efetivos_licenca_especial,
        "btm_nr_civis_efetivos_licenca_especial": btm_nr_civis_efetivos_licenca_especial,
        "btm_nr_efetivos_licenca_ilimitada": btm_nr_efetivos_licenca_ilimitada,
        "btm_nr_oficiais_efetivos_licenca_ilimitada": btm_nr_oficiais_efetivos_licenca_ilimitada,
        "btm_nr_sargentos_efetivos_licenca_ilimitada": btm_nr_sargentos_efetivos_licenca_ilimitada,
        "btm_nr_pracas_efetivos_licenca_ilimitada": btm_nr_pracas_efetivos_licenca_ilimitada,
        "btm_nr_civis_efetivos_licenca_ilimitada": btm_nr_civis_efetivos_licenca_ilimitada,
        "btm_nr_efetivos_licenca_outras": btm_nr_efetivos_licenca_outras,
        "btm_nr_oficiais_efetivos_licenca_outras": btm_nr_oficiais_efetivos_licenca_outras,
        "btm_nr_sargentos_efetivos_licenca_outras": btm_nr_sargentos_efetivos_licenca_outras,
        "btm_nr_pracas_efetivos_licenca_outras": btm_nr_pracas_efetivos_licenca_outras,
        "btm_nr_civis_efetivos_licenca_outras": btm_nr_civis_efetivos_licenca_outras,
        "btm_nr_efetivos_dispensa": btm_nr_efetivos_dispensa,
        "btm_nr_oficiais_efetivos_dispensa": btm_nr_oficiais_efetivos_dispensa,
        "btm_nr_sargentos_efetivos_dispensa": btm_nr_sargentos_efetivos_dispensa,
        "btm_nr_pracas_efetivos_dispensa": btm_nr_pracas_efetivos_dispensa,
        "btm_nr_civis_efetivos_dispensa": btm_nr_civis_efetivos_dispensa,
        "btm_nr_efetivos_diligencia": btm_nr_efetivos_diligencia,
        "btm_nr_oficiais_efetivos_diligencia": btm_nr_oficiais_efetivos_diligencia,
        "btm_nr_sargentos_efetivos_diligencia": btm_nr_sargentos_efetivos_diligencia,
        "btm_nr_pracas_efetivos_diligencia": btm_nr_pracas_efetivos_diligencia,
        "btm_nr_civis_efetivos_diligencia": btm_nr_civis_efetivos_diligencia,
        "btm_nr_efetivos_diligencia_fnd": btm_nr_efetivos_diligencia_fnd,
        "btm_nr_oficiais_efetivos_diligencia_fnd": btm_nr_oficiais_efetivos_diligencia_fnd,
        "btm_nr_sargentos_efetivos_diligencia_fnd": btm_nr_sargentos_efetivos_diligencia_fnd,
        "btm_nr_pracas_efetivos_diligencia_fnd": btm_nr_pracas_efetivos_diligencia_fnd,
        "btm_nr_civis_efetivos_diligencia_fnd": btm_nr_civis_efetivos_diligencia_fnd,
        "btm_nr_efetivos_diligencia_curso_estagio": btm_nr_efetivos_diligencia_curso_estagio,
        "btm_nr_oficiais_efetivos_diligencia_curso_estagio": btm_nr_oficiais_efetivos_diligencia_curso_estagio,
        "btm_nr_sargentos_efetivos_diligencia_curso_estagio": btm_nr_sargentos_efetivos_diligencia_curso_estagio,
        "btm_nr_pracas_efetivos_diligencia_curso_estagio": btm_nr_pracas_efetivos_diligencia_curso_estagio,
        "btm_nr_civis_efetivos_diligencia_curso_estagio": btm_nr_civis_efetivos_diligencia_curso_estagio,
        "btm_nr_efetivos_diligencia_outras": btm_nr_efetivos_diligencia_outras,
        "btm_nr_oficiais_efetivos_diligencia_outras": btm_nr_oficiais_efetivos_diligencia_outras,
        "btm_nr_sargentos_efetivos_diligencia_outras": btm_nr_sargentos_efetivos_diligencia_outras,
        "btm_nr_pracas_efetivos_diligencia_outras": btm_nr_pracas_efetivos_diligencia_outras,
        "btm_nr_civis_efetivos_diligencia_outras": btm_nr_civis_efetivos_diligencia_outras,
        "btm_nr_efetivos_guia_marcha": btm_nr_efetivos_guia_marcha,
        "btm_nr_oficiais_efetivos_guia_marcha": btm_nr_oficiais_efetivos_guia_marcha,
        "btm_nr_sargentos_efetivos_guia_marcha": btm_nr_sargentos_efetivos_guia_marcha,
        "btm_nr_pracas_efetivos_guia_marcha": btm_nr_pracas_efetivos_guia_marcha,
        "btm_nr_civis_efetivos_guia_marcha": btm_nr_civis_efetivos_guia_marcha,
        "btm_nr_efetivos_curso_estagio": btm_nr_efetivos_curso_estagio,
        "btm_nr_oficiais_efetivos_curso_estagio": btm_nr_oficiais_efetivos_curso_estagio,
        "btm_nr_sargentos_efetivos_curso_estagio": btm_nr_sargentos_efetivos_curso_estagio,
        "btm_nr_pracas_efetivos_curso_estagio": btm_nr_pracas_efetivos_curso_estagio,
        "btm_nr_civis_efetivos_curso_estagio": btm_nr_civis_efetivos_curso_estagio,
        "btm_nr_efetivos_convalescenca": btm_nr_efetivos_convalescenca,
        "btm_nr_oficiais_efetivos_convalescenca": btm_nr_oficiais_efetivos_convalescenca,
        "btm_nr_sargentos_efetivos_convalescenca": btm_nr_sargentos_efetivos_convalescenca,
        "btm_nr_pracas_efetivos_convalescenca": btm_nr_pracas_efetivos_convalescenca,
        "btm_nr_civis_efetivos_convalescenca": btm_nr_civis_efetivos_convalescenca,
        "btm_nr_efetivos_convalescenca_domicilio": btm_nr_efetivos_convalescenca_domicilio,
        "btm_nr_oficiais_efetivos_convalescenca_domicilio": btm_nr_oficiais_efetivos_convalescenca_domicilio,
        "btm_nr_sargentos_efetivos_convalescenca_domicilio": btm_nr_sargentos_efetivos_convalescenca_domicilio,
        "btm_nr_pracas_efetivos_convalescenca_domicilio": btm_nr_pracas_efetivos_convalescenca_domicilio,
        "btm_nr_civis_efetivos_convalescenca_domicilio": btm_nr_civis_efetivos_convalescenca_domicilio,
        "btm_nr_efetivos_convalescenca_unidade": btm_nr_efetivos_convalescenca_unidade,
        "btm_nr_oficiais_efetivos_convalescenca_unidade": btm_nr_oficiais_efetivos_convalescenca_unidade,
        "btm_nr_sargentos_efetivos_convalescenca_unidade": btm_nr_sargentos_efetivos_convalescenca_unidade,
        "btm_nr_pracas_efetivos_convalescenca_unidade": btm_nr_pracas_efetivos_convalescenca_unidade,
        "btm_nr_civis_efetivos_convalescenca_unidade": btm_nr_civis_efetivos_convalescenca_unidade,
        "btm_nr_efetivos_consulta_externa": btm_nr_efetivos_consulta_externa,
        "btm_nr_oficiais_efetivos_consulta_externa": btm_nr_oficiais_efetivos_consulta_externa,
        "btm_nr_sargentos_efetivos_consulta_externa": btm_nr_sargentos_efetivos_consulta_externa,
        "btm_nr_pracas_efetivos_consulta_externa": btm_nr_pracas_efetivos_consulta_externa,
        "btm_nr_civis_efetivos_consulta_externa": btm_nr_civis_efetivos_consulta_externa,
        "btm_nr_efetivos_baixa_hospitalar": btm_nr_efetivos_baixa_hospitalar,
        "btm_nr_oficiais_efetivos_baixa_hospitalar": btm_nr_oficiais_efetivos_baixa_hospitalar,
        "btm_nr_sargentos_efetivos_baixa_hospitalar": btm_nr_sargentos_efetivos_baixa_hospitalar,
        "btm_nr_pracas_efetivos_baixa_hospitalar": btm_nr_pracas_efetivos_baixa_hospitalar,
        "btm_nr_civis_efetivos_baixa_hospitalar": btm_nr_civis_efetivos_baixa_hospitalar,
        "btm_nr_efetivos_cit": btm_nr_efetivos_cit,
        "btm_nr_oficiais_efetivos_cit": btm_nr_oficiais_efetivos_cit,
        "btm_nr_sargentos_efetivos_cit": btm_nr_sargentos_efetivos_cit,
        "btm_nr_pracas_efetivos_cit": btm_nr_pracas_efetivos_cit,
        "btm_nr_civis_efetivos_cit": btm_nr_civis_efetivos_cit,
        "btm_nr_efetivos_ausente_sl": btm_nr_efetivos_ausente_sl,
        "btm_nr_oficiais_efetivos_ausente_sl": btm_nr_oficiais_efetivos_ausente_sl,
        "btm_nr_sargentos_efetivos_ausente_sl": btm_nr_sargentos_efetivos_ausente_sl,
        "btm_nr_pracas_efetivos_ausente_sl": btm_nr_pracas_efetivos_ausente_sl,
        "btm_nr_civis_efetivos_ausente_sl": btm_nr_civis_efetivos_ausente_sl,
        "btm_nr_efetivos_preso_detido": btm_nr_efetivos_preso_detido,
        "btm_nr_oficiais_efetivos_preso_detido": btm_nr_oficiais_efetivos_preso_detido,
        "btm_nr_sargentos_efetivos_preso_detido": btm_nr_sargentos_efetivos_preso_detido,
        "btm_nr_pracas_efetivos_preso_detido": btm_nr_pracas_efetivos_preso_detido,
        "btm_nr_civis_efetivos_preso_detido": btm_nr_civis_efetivos_preso_detido,
        "previsao": previsao,
        "lembretes_check": lembretes_check,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/btm/secretaria/imprimir_previsao_semanal.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_global_chamada_seg_1_5(request):
    hoje = timezone.now()

    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,
        'hoje': hoje,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/seg_1_5.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_global_chamada_seg_8_12(request):
    hoje = timezone.now()

    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/seg_8_12.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_global_chamada_ter_m1_4(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/ter_m1_4.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_global_chamada_ter_7_11(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/ter_7_11.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_global_chamada_qua_m2_3(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/qua_m2_3.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_global_chamada_qua_6_10(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/qua_6_10.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_global_chamada_qui_m3_2(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/qui_m3_2.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_global_chamada_qui_5_9(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/qui_5_9.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_global_chamada_sex_m4_1(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/sex_m4_1.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_global_chamada_sex_4_8(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/sex_4_8.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_global_chamada_sab_3_7(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/sab_3_7.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_global_chamada_sab_10_14(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/sab_10_14.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_global_chamada_dom_2_6(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/dom_2_6.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_global_chamada_dom_9_13(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/dom_9_13.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_graduados_chamada_seg_1_5(request):
    hoje = timezone.now()

    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") | Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,
        'hoje': hoje,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/seg_1_5.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_graduados_chamada_seg_8_12(request):
    hoje = timezone.now()

    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") | Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/seg_8_12.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_graduados_chamada_ter_m1_4(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") | Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/ter_m1_4.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_graduados_chamada_ter_7_11(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") | Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/ter_7_11.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_graduados_chamada_qua_m2_3(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") | Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/qua_m2_3.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_graduados_chamada_qua_6_10(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") | Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/qua_6_10.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_graduados_chamada_qui_m3_2(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") | Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/qui_m3_2.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_graduados_chamada_qui_5_9(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") | Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/qui_5_9.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_graduados_chamada_sex_m4_1(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") | Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/sex_m4_1.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_graduados_chamada_sex_4_8(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") | Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/sex_4_8.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_graduados_chamada_sab_3_7(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") | Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/sab_3_7.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_graduados_chamada_sab_10_14(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") | Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/sab_10_14.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_graduados_chamada_dom_2_6(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") | Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/dom_2_6.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_graduados_chamada_dom_9_13(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") | Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/dom_9_13.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_chamada_seg_1_5(request):
    hoje = timezone.now()

    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
                                                        ).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,
        'hoje': hoje,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/seg_1_5.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_chamada_seg_8_12(request):
    hoje = timezone.now()

    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/seg_8_12.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_chamada_ter_m1_4(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/ter_m1_4.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_chamada_ter_7_11(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/ter_7_11.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_chamada_qua_m2_3(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/qua_m2_3.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_chamada_qua_6_10(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/qua_6_10.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_chamada_qui_m3_2(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/qui_m3_2.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_chamada_qui_5_9(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/qui_5_9.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_chamada_sex_m4_1(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/sex_m4_1.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_chamada_sex_4_8(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/sex_4_8.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_chamada_sab_3_7(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/sab_3_7.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_chamada_sab_10_14(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/sab_10_14.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_chamada_dom_2_6(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/dom_2_6.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_semanal_chamada_dom_9_13(request):
    hoje = timezone.now()

    data_m4 = hoje - timedelta(days=4)
    data_m3 = hoje - timedelta(days=3)
    data_m2 = hoje - timedelta(days=2)
    data_m1 = hoje - timedelta(days=1)
    data_1 = hoje
    data_2 = hoje + timedelta(days=1)
    data_3 = hoje + timedelta(days=2)
    data_4 = hoje + timedelta(days=3)
    data_5 = hoje + timedelta(days=4)
    data_6 = hoje + timedelta(days=5)
    data_7 = hoje + timedelta(days=6)
    data_8 = hoje + timedelta(days=7)
    data_9 = hoje + timedelta(days=8)
    data_10 = hoje + timedelta(days=9)
    data_11 = hoje + timedelta(days=10)
    data_12 = hoje + timedelta(days=11)
    data_13 = hoje + timedelta(days=12)
    data_14 = hoje + timedelta(days=13)
    data_15 = hoje + timedelta(days=14)
    data_16 = hoje + timedelta(days=15)
    data_17 = hoje + timedelta(days=16)
    data_18 = hoje + timedelta(days=17)
    data_19 = hoje + timedelta(days=18)
    data_20 = hoje + timedelta(days=19)

    data_1_dezembro = data_1.month == 12
    data_2_dezembro = data_2.month == 12
    data_3_dezembro = data_3.month == 12
    data_4_dezembro = data_4.month == 12
    data_5_dezembro = data_5.month == 12
    data_6_dezembro = data_6.month == 12
    data_7_dezembro = data_7.month == 12
    data_8_dezembro = data_8.month == 12
    data_9_dezembro = data_9.month == 12
    data_10_dezembro = data_10.month == 12
    data_11_dezembro = data_11.month == 12
    data_12_dezembro = data_12.month == 12
    data_13_dezembro = data_13.month == 12
    data_14_dezembro = data_14.month == 12
    data_15_dezembro = data_15.month == 12
    data_16_dezembro = data_16.month == 12
    data_17_dezembro = data_17.month == 12
    data_18_dezembro = data_18.month == 12
    data_19_dezembro = data_19.month == 12
    data_20_dezembro = data_20.month == 12

    semana_atual_date = hoje.strftime("%V")

    semana_atual = (int(semana_atual_date))

    hoje_mais_15_dias = timezone.now() + timedelta(days=15)

    semana_futura_date = hoje_mais_15_dias.strftime("%V")

    semana_futura = (int(semana_futura_date))

    diferenca_semanas = (int(semana_futura_date) - int(semana_atual_date))

    user = request.user.id

    lembretes = PessoaVinculadaLembretes.objects.filter(user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_data_1 = data_1.isoweekday() in (6, 7) or data_1.date() in feriados
    ar_data_2 = data_2.isoweekday() in (6, 7) or data_2.date() in feriados
    ar_data_3 = data_3.isoweekday() in (6, 7) or data_3.date() in feriados
    ar_data_4 = data_4.isoweekday() in (6, 7) or data_4.date() in feriados
    ar_data_5 = data_5.isoweekday() in (6, 7) or data_5.date() in feriados
    ar_data_6 = data_6.isoweekday() in (6, 7) or data_6.date() in feriados
    ar_data_7 = data_7.isoweekday() in (6, 7) or data_7.date() in feriados
    ar_data_8 = data_8.isoweekday() in (6, 7) or data_8.date() in feriados
    ar_data_9 = data_9.isoweekday() in (6, 7) or data_9.date() in feriados
    ar_data_10 = data_10.isoweekday() in (6, 7) or data_10.date() in feriados
    ar_data_11 = data_11.isoweekday() in (6, 7) or data_11.date() in feriados
    ar_data_12 = data_12.isoweekday() in (6, 7) or data_12.date() in feriados
    ar_data_13 = data_13.isoweekday() in (6, 7) or data_13.date() in feriados
    ar_data_14 = data_14.isoweekday() in (6, 7) or data_14.date() in feriados
    ar_data_15 = data_15.isoweekday() in (6, 7) or data_15.date() in feriados
    ar_data_16 = data_16.isoweekday() in (6, 7) or data_16.date() in feriados
    ar_data_17 = data_17.isoweekday() in (6, 7) or data_17.date() in feriados
    ar_data_18 = data_18.isoweekday() in (6, 7) or data_18.date() in feriados
    ar_data_19 = data_19.isoweekday() in (6, 7) or data_19.date() in feriados
    ar_data_20 = data_20.isoweekday() in (6, 7) or data_20.date() in feriados

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="BTm/CTmAp")

    context = {
        'semana': semana,
        'hoje': hoje,
        'semana_atual': semana_atual,
        'hoje_mais_15_dias': hoje_mais_15_dias,
        'semana_futura': semana_futura,
        'diferenca_semanas': diferenca_semanas,
        'user': user,
        'lembretes': lembretes,

        'pessoas_vinculadas': pessoas_vinculadas,

        'data_m1': data_m1,
        'data_m2': data_m2,
        'data_m3': data_m3,
        'data_m4': data_m4,
        'data_1': data_1,
        'data_2': data_2,
        'data_3': data_3,
        'data_4': data_4,
        'data_5': data_5,
        'data_6': data_6,
        'data_7': data_7,
        'data_8': data_8,
        'data_9': data_9,
        'data_10': data_10,
        'data_11': data_11,
        'data_12': data_12,
        'data_13': data_13,
        'data_14': data_14,
        'data_15': data_15,
        'data_16': data_16,
        'data_17': data_17,
        'data_18': data_18,
        'data_19': data_19,
        'data_20': data_20,

        'data_1_dezembro': data_1_dezembro,
        'data_2_dezembro': data_2_dezembro,
        'data_3_dezembro': data_3_dezembro,
        'data_4_dezembro': data_4_dezembro,
        'data_5_dezembro': data_5_dezembro,
        'data_6_dezembro': data_6_dezembro,
        'data_7_dezembro': data_7_dezembro,
        'data_8_dezembro': data_8_dezembro,
        'data_9_dezembro': data_9_dezembro,
        'data_10_dezembro': data_10_dezembro,
        'data_11_dezembro': data_11_dezembro,
        'data_12_dezembro': data_12_dezembro,
        'data_13_dezembro': data_13_dezembro,
        'data_14_dezembro': data_14_dezembro,
        'data_15_dezembro': data_15_dezembro,
        'data_16_dezembro': data_16_dezembro,
        'data_17_dezembro': data_17_dezembro,
        'data_18_dezembro': data_18_dezembro,
        'data_19_dezembro': data_19_dezembro,
        'data_20_dezembro': data_20_dezembro,

        'ar_data_1': ar_data_1,
        'ar_data_2': ar_data_2,
        'ar_data_3': ar_data_3,
        'ar_data_4': ar_data_4,
        'ar_data_5': ar_data_5,
        'ar_data_6': ar_data_6,
        'ar_data_7': ar_data_7,
        'ar_data_8': ar_data_8,
        'ar_data_9': ar_data_9,
        'ar_data_10': ar_data_10,
        'ar_data_11': ar_data_11,
        'ar_data_12': ar_data_12,
        'ar_data_13': ar_data_13,
        'ar_data_14': ar_data_14,
        'ar_data_15': ar_data_15,
        'ar_data_16': ar_data_16,
        'ar_data_17': ar_data_17,
        'ar_data_18': ar_data_18,
        'ar_data_19': ar_data_19,
        'ar_data_20': ar_data_20,

    }

    return render(request, 'gestao/btm/secretaria/pauta_chamada/dom_9_13.html', context)
