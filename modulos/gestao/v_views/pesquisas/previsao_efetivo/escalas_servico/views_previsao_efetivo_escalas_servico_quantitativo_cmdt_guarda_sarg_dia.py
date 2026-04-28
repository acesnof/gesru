from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.filters import *
from modulos.gestao.decorators import *
from django.db.models import Q
from datetime import timedelta


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_previsao_efetivo_escalas_servico, login_url='/acesso_negado/')
def previsao_efetivo_escalas_servico_cmdt_guarda_sarg_dia(request):
    feriados_anuais = FeriadosGlobal.objects.all()

    field_name_minimo_graduados = 'minimo_graduados'
    obj_minimo_graduados = GestaoEfetivosPlaneamentoFeriasThresholds.objects.first()
    field_object_minimo_graduados = GestaoEfetivosPlaneamentoFeriasThresholds._meta.get_field(field_name_minimo_graduados)
    minimo_graduados = field_object_minimo_graduados.value_from_object(obj_minimo_graduados)

    field_name_minimo_pracas = 'minimo_pracas'
    obj_minimo_pracas = GestaoEfetivosPlaneamentoFeriasThresholds.objects.first()
    field_object_minimo_pracas = GestaoEfetivosPlaneamentoFeriasThresholds._meta.get_field(field_name_minimo_pracas)
    minimo_pracas = field_object_minimo_pracas.value_from_object(obj_minimo_pracas)

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y").replace(hour=10, minute=30)
        data_convertida_inicio = datetime.datetime.strptime(data, "%d/%m/%Y").replace(hour=00, minute=1)
        data_convertida_fim = datetime.datetime.strptime(data, "%d/%m/%Y").replace(hour=23, minute=59)
    else:
        data_convertida = timezone.now().replace(hour=10, minute=30)
        data_convertida_inicio = timezone.now().replace(hour=00, minute=1)
        data_convertida_fim = timezone.now().replace(hour=23, minute=59)

    dia_1 = data_convertida
    dia_1_inicio = data_convertida_inicio
    dia_1_fim = data_convertida_fim

    dia_2 = data_convertida + timedelta(days=1)
    dia_2_inicio = data_convertida_inicio + timedelta(days=1)
    dia_2_fim = data_convertida_fim + timedelta(days=1)

    dia_3 = data_convertida + timedelta(days=2)
    dia_3_inicio = data_convertida_inicio + timedelta(days=2)
    dia_3_fim = data_convertida_fim + timedelta(days=2)

    dia_4 = data_convertida + timedelta(days=3)
    dia_4_inicio = data_convertida_inicio + timedelta(days=3)
    dia_4_fim = data_convertida_fim + timedelta(days=3)

    dia_5 = data_convertida + timedelta(days=4)
    dia_5_inicio = data_convertida_inicio + timedelta(days=4)
    dia_5_fim = data_convertida_fim + timedelta(days=4)

    dia_6 = data_convertida + timedelta(days=5)
    dia_6_inicio = data_convertida_inicio + timedelta(days=5)
    dia_6_fim = data_convertida_fim + timedelta(days=5)

    dia_7 = data_convertida + timedelta(days=6)
    dia_7_inicio = data_convertida_inicio + timedelta(days=6)
    dia_7_fim = data_convertida_fim + timedelta(days=6)

    dia_8 = data_convertida + timedelta(days=7)
    dia_8_inicio = data_convertida_inicio + timedelta(days=7)
    dia_8_fim = data_convertida_fim + timedelta(days=7)

    dia_9 = data_convertida + timedelta(days=8)
    dia_9_inicio = data_convertida_inicio + timedelta(days=8)
    dia_9_fim = data_convertida_fim + timedelta(days=8)

    dia_10 = data_convertida + timedelta(days=9)
    dia_10_inicio = data_convertida_inicio + timedelta(days=9)
    dia_10_fim = data_convertida_fim + timedelta(days=9)

    dia_11 = data_convertida + timedelta(days=10)
    dia_11_inicio = data_convertida_inicio + timedelta(days=10)
    dia_11_fim = data_convertida_fim + timedelta(days=10)

    dia_12 = data_convertida + timedelta(days=11)
    dia_12_inicio = data_convertida_inicio + timedelta(days=11)
    dia_12_fim = data_convertida_fim + timedelta(days=11)

    dia_13 = data_convertida + timedelta(days=12)
    dia_13_inicio = data_convertida_inicio + timedelta(days=12)
    dia_13_fim = data_convertida_fim + timedelta(days=12)

    dia_14 = data_convertida + timedelta(days=13)
    dia_14_inicio = data_convertida_inicio + timedelta(days=13)
    dia_14_fim = data_convertida_fim + timedelta(days=13)

    dia_15 = data_convertida + timedelta(days=14)
    dia_15_inicio = data_convertida_inicio + timedelta(days=14)
    dia_15_fim = data_convertida_fim + timedelta(days=14)

    dia_16 = data_convertida + timedelta(days=15)
    dia_16_inicio = data_convertida_inicio + timedelta(days=15)
    dia_16_fim = data_convertida_fim + timedelta(days=15)

    dia_17 = data_convertida + timedelta(days=16)
    dia_17_inicio = data_convertida_inicio + timedelta(days=16)
    dia_17_fim = data_convertida_fim + timedelta(days=16)

    dia_18 = data_convertida + timedelta(days=17)
    dia_18_inicio = data_convertida_inicio + timedelta(days=17)
    dia_18_fim = data_convertida_fim + timedelta(days=17)

    dia_19 = data_convertida + timedelta(days=18)
    dia_19_inicio = data_convertida_inicio + timedelta(days=18)
    dia_19_fim = data_convertida_fim + timedelta(days=18)

    dia_20 = data_convertida + timedelta(days=19)
    dia_20_inicio = data_convertida_inicio + timedelta(days=19)
    dia_20_fim = data_convertida_fim + timedelta(days=19)

    dia_21 = data_convertida + timedelta(days=20)
    dia_21_inicio = data_convertida_inicio + timedelta(days=20)
    dia_21_fim = data_convertida_fim + timedelta(days=20)

    dia_22 = data_convertida + timedelta(days=21)
    dia_22_inicio = data_convertida_inicio + timedelta(days=21)
    dia_22_fim = data_convertida_fim + timedelta(days=21)

    dia_23 = data_convertida + timedelta(days=22)
    dia_23_inicio = data_convertida_inicio + timedelta(days=22)
    dia_23_fim = data_convertida_fim + timedelta(days=22)

    dia_24 = data_convertida + timedelta(days=23)
    dia_24_inicio = data_convertida_inicio + timedelta(days=23)
    dia_24_fim = data_convertida_fim + timedelta(days=23)

    dia_25 = data_convertida + timedelta(days=24)
    dia_25_inicio = data_convertida_inicio + timedelta(days=24)
    dia_25_fim = data_convertida_fim + timedelta(days=24)

    dia_26 = data_convertida + timedelta(days=25)
    dia_26_inicio = data_convertida_inicio + timedelta(days=25)
    dia_26_fim = data_convertida_fim + timedelta(days=25)

    dia_27 = data_convertida + timedelta(days=26)
    dia_27_inicio = data_convertida_inicio + timedelta(days=26)
    dia_27_fim = data_convertida_fim + timedelta(days=26)

    dia_28 = data_convertida + timedelta(days=27)
    dia_28_inicio = data_convertida_inicio + timedelta(days=27)
    dia_28_fim = data_convertida_fim + timedelta(days=27)

    dia_29 = data_convertida + timedelta(days=28)
    dia_29_inicio = data_convertida_inicio + timedelta(days=28)
    dia_29_fim = data_convertida_fim + timedelta(days=28)

    dia_30 = data_convertida + timedelta(days=29)
    dia_30_inicio = data_convertida_inicio + timedelta(days=29)
    dia_30_fim = data_convertida_fim + timedelta(days=29)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    ar_dia_1 = dia_1.isoweekday() in (6, 7) or dia_1.date() in feriados
    ar_dia_2 = dia_2.isoweekday() in (6, 7) or dia_2.date() in feriados
    ar_dia_3 = dia_3.isoweekday() in (6, 7) or dia_3.date() in feriados
    ar_dia_4 = dia_4.isoweekday() in (6, 7) or dia_4.date() in feriados
    ar_dia_5 = dia_5.isoweekday() in (6, 7) or dia_5.date() in feriados
    ar_dia_6 = dia_6.isoweekday() in (6, 7) or dia_6.date() in feriados
    ar_dia_7 = dia_7.isoweekday() in (6, 7) or dia_7.date() in feriados
    ar_dia_8 = dia_8.isoweekday() in (6, 7) or dia_8.date() in feriados
    ar_dia_9 = dia_9.isoweekday() in (6, 7) or dia_9.date() in feriados
    ar_dia_10 = dia_10.isoweekday() in (6, 7) or dia_10.date() in feriados
    ar_dia_11 = dia_11.isoweekday() in (6, 7) or dia_11.date() in feriados
    ar_dia_12 = dia_12.isoweekday() in (6, 7) or dia_12.date() in feriados
    ar_dia_13 = dia_13.isoweekday() in (6, 7) or dia_13.date() in feriados
    ar_dia_14 = dia_14.isoweekday() in (6, 7) or dia_14.date() in feriados
    ar_dia_15 = dia_15.isoweekday() in (6, 7) or dia_15.date() in feriados
    ar_dia_16 = dia_16.isoweekday() in (6, 7) or dia_16.date() in feriados
    ar_dia_17 = dia_17.isoweekday() in (6, 7) or dia_17.date() in feriados
    ar_dia_18 = dia_18.isoweekday() in (6, 7) or dia_18.date() in feriados
    ar_dia_19 = dia_19.isoweekday() in (6, 7) or dia_19.date() in feriados
    ar_dia_20 = dia_20.isoweekday() in (6, 7) or dia_20.date() in feriados
    ar_dia_21 = dia_21.isoweekday() in (6, 7) or dia_21.date() in feriados
    ar_dia_22 = dia_22.isoweekday() in (6, 7) or dia_22.date() in feriados
    ar_dia_23 = dia_23.isoweekday() in (6, 7) or dia_23.date() in feriados
    ar_dia_24 = dia_24.isoweekday() in (6, 7) or dia_24.date() in feriados
    ar_dia_25 = dia_25.isoweekday() in (6, 7) or dia_25.date() in feriados
    ar_dia_26 = dia_26.isoweekday() in (6, 7) or dia_26.date() in feriados
    ar_dia_27 = dia_27.isoweekday() in (6, 7) or dia_27.date() in feriados
    ar_dia_28 = dia_28.isoweekday() in (6, 7) or dia_28.date() in feriados
    ar_dia_29 = dia_29.isoweekday() in (6, 7) or dia_29.date() in feriados
    ar_dia_30 = dia_30.isoweekday() in (6, 7) or dia_30.date() in feriados

    estado_of_sup_ass = EscalasServicoUnidade.objects.filter(Q(codigo="OFSUPASS") & Q(estado=True))
    estado_of_dia = EscalasServicoUnidade.objects.filter(Q(codigo="OFDIA") & Q(estado=True))
    estado_grad_dia = EscalasServicoUnidade.objects.filter(Q(codigo="GRADDIA") & Q(estado=True))
    estado_cmdt_guarda_sarg_dia = EscalasServicoUnidade.objects.filter(Q(codigo="CMDTGUARDA_SARGDIA") & Q(estado=True))
    estado_cmdt_guarda = EscalasServicoUnidade.objects.filter(Q(codigo="CMDTGUARDA") & Q(estado=True))
    estado_sarg_dia = EscalasServicoUnidade.objects.filter(Q(codigo="SARGDIA") & Q(estado=True))
    estado_cb_guarda = EscalasServicoUnidade.objects.filter(Q(codigo="CBGUARDA") & Q(estado=True))
    estado_cb_dia = EscalasServicoUnidade.objects.filter(Q(codigo="CBDIA") & Q(estado=True))
    estado_pl_guarda = EscalasServicoUnidade.objects.filter(Q(codigo="PLGUARDA") & Q(estado=True))
    estado_ref_pl_guarda = EscalasServicoUnidade.objects.filter(Q(codigo="REFGUARDA") & Q(estado=True))
    estado_cond_dia = EscalasServicoUnidade.objects.filter(Q(codigo="CONDDIA") & Q(estado=True))

    nr_ef_cmdt_guarda_sarg_dia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).count()

    nr_pre_cmdt_guarda_sarg_dia_dia_1 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_1_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_1_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_1_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_1) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_1) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_1_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_1_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_1_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_1 > 0:
        rc_cmdt_guarda_sarg_dia_dia_1 = (nr_pre_cmdt_guarda_sarg_dia_dia_1 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_1 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_2 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_2_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_2_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_2_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_2) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_2) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_2_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_2_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_2_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_2 > 0:
        rc_cmdt_guarda_sarg_dia_dia_2 = (nr_pre_cmdt_guarda_sarg_dia_dia_2 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_2 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_3 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_3_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_3_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_3_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_3) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_3) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_3_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_3_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_3_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_3 > 0:
        rc_cmdt_guarda_sarg_dia_dia_3 = (nr_pre_cmdt_guarda_sarg_dia_dia_3 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_3 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_4 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_4_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_4_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_4_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_4) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_4) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_4_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_4_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_4_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_4 > 0:
        rc_cmdt_guarda_sarg_dia_dia_4 = (nr_pre_cmdt_guarda_sarg_dia_dia_4 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_4 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_5 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_5_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_5_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_5_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_5) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_5) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_5_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_5_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_5_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_5 > 0:
        rc_cmdt_guarda_sarg_dia_dia_5 = (nr_pre_cmdt_guarda_sarg_dia_dia_5 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_5 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_6 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_6_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_6_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_6_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_6) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_6) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_6_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_6_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_6_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_6 > 0:
        rc_cmdt_guarda_sarg_dia_dia_6 = (nr_pre_cmdt_guarda_sarg_dia_dia_6 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_6 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_7 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_7_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_7_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_7_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_7) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_7) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_7_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_7_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_7_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_7 > 0:
        rc_cmdt_guarda_sarg_dia_dia_7 = (nr_pre_cmdt_guarda_sarg_dia_dia_7 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_7 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_8 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_8_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_8_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_8_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_8) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_8) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_8_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_8_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_8_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_8 > 0:
        rc_cmdt_guarda_sarg_dia_dia_8 = (nr_pre_cmdt_guarda_sarg_dia_dia_8 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_8 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_9 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_9_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_9_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_9_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_9) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_9) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_9_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_9_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_9_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_9 > 0:
        rc_cmdt_guarda_sarg_dia_dia_9 = (nr_pre_cmdt_guarda_sarg_dia_dia_9 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_9 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_10 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_10_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_10_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_10_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_10) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_10) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_10_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_10_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_10_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_10 > 0:
        rc_cmdt_guarda_sarg_dia_dia_10 = (nr_pre_cmdt_guarda_sarg_dia_dia_10 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_10 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_11 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_11_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_11_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_11_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_11) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_11) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_11_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_11_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_11_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_11 > 0:
        rc_cmdt_guarda_sarg_dia_dia_11 = (nr_pre_cmdt_guarda_sarg_dia_dia_11 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_11 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_12 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_12_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_12_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_12_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_12) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_12) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_12_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_12_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_12_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_12 > 0:
        rc_cmdt_guarda_sarg_dia_dia_12 = (nr_pre_cmdt_guarda_sarg_dia_dia_12 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_12 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_13 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_13_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_13_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_13_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_13) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_13) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_13_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_13_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_13_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_13 > 0:
        rc_cmdt_guarda_sarg_dia_dia_13 = (nr_pre_cmdt_guarda_sarg_dia_dia_13 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_13 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_14 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_14_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_14_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_14_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_14) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_14) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_14_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_14_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_14_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_14 > 0:
        rc_cmdt_guarda_sarg_dia_dia_14 = (nr_pre_cmdt_guarda_sarg_dia_dia_14 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_14 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_15 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_15_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_15_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_15_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_15) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_15) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_15_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_15_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_15_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_15 > 0:
        rc_cmdt_guarda_sarg_dia_dia_15 = (nr_pre_cmdt_guarda_sarg_dia_dia_15 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_15 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_16 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_16_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_16_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_16_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_16) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_16) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_16_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_16_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_16_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_16 > 0:
        rc_cmdt_guarda_sarg_dia_dia_16 = (nr_pre_cmdt_guarda_sarg_dia_dia_16 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_16 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_17 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_17_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_17_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_17_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_17) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_17) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_17_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_17_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_17_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_17 > 0:
        rc_cmdt_guarda_sarg_dia_dia_17 = (nr_pre_cmdt_guarda_sarg_dia_dia_17 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_17 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_18 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_18_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_18_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_18_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_18) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_18) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_18_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_18_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_18_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_18 > 0:
        rc_cmdt_guarda_sarg_dia_dia_18 = (nr_pre_cmdt_guarda_sarg_dia_dia_18 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_18 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_19 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_19_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_19_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_19_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_19) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_19) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_19_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_19_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_19_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_19 > 0:
        rc_cmdt_guarda_sarg_dia_dia_19 = (nr_pre_cmdt_guarda_sarg_dia_dia_19 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_19 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_20 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_20_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_20_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_20_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_20) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_20) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_20_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_20_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_20_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_20 > 0:
        rc_cmdt_guarda_sarg_dia_dia_20 = (nr_pre_cmdt_guarda_sarg_dia_dia_20 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_20 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_21 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_21_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_21_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_21_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_21) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_21) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_21_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_21_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_21_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_21 > 0:
        rc_cmdt_guarda_sarg_dia_dia_21 = (nr_pre_cmdt_guarda_sarg_dia_dia_21 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_21 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_22 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_22_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_22_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_22_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_22) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_22) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_22_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_22_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_22_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_22 > 0:
        rc_cmdt_guarda_sarg_dia_dia_22 = (nr_pre_cmdt_guarda_sarg_dia_dia_22 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_22 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_23 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_23_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_23_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_23_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_23) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_23) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_23_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_23_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_23_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_23 > 0:
        rc_cmdt_guarda_sarg_dia_dia_23 = (nr_pre_cmdt_guarda_sarg_dia_dia_23 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_23 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_24 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_24_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_24_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_24_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_24) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_24) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_24_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_24_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_24_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_24 > 0:
        rc_cmdt_guarda_sarg_dia_dia_24 = (nr_pre_cmdt_guarda_sarg_dia_dia_24 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_24 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_25 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_25_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_25_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_25_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_25) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_25) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_25_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_25_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_25_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_25 > 0:
        rc_cmdt_guarda_sarg_dia_dia_25 = (nr_pre_cmdt_guarda_sarg_dia_dia_25 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_25 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_26 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_26_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_26_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_26_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_26) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_26) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_26_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_26_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_26_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_26 > 0:
        rc_cmdt_guarda_sarg_dia_dia_26 = (nr_pre_cmdt_guarda_sarg_dia_dia_26 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_26 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_27 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_27_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_27_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_27_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_27) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_27) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_27_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_27_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_27_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_27 > 0:
        rc_cmdt_guarda_sarg_dia_dia_27 = (nr_pre_cmdt_guarda_sarg_dia_dia_27 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_27 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_28 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_28_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_28_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_28_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_28) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_28) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_28_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_28_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_28_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_28 > 0:
        rc_cmdt_guarda_sarg_dia_dia_28 = (nr_pre_cmdt_guarda_sarg_dia_dia_28 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_28 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_29 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_29_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_29_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_29_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_29) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_29) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_29_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_29_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_29_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_29 > 0:
        rc_cmdt_guarda_sarg_dia_dia_29 = (nr_pre_cmdt_guarda_sarg_dia_dia_29 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_29 = 0

    nr_pre_cmdt_guarda_sarg_dia_dia_30 = (PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
        (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
         Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_30_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_30_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_30_fim) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_30) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_30) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_30_inicio) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__continuacao_licenca=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__dispensa_servico=True) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))).difference(
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__estado=True) |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__estado=True)) &
            (Q(user__pessoa_vinculada_servico_interno_unidade__escala_1__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_2__codigo="CMDTGUARDA_SARGDIA") |
             Q(user__pessoa_vinculada_servico_interno_unidade__escala_3__codigo="CMDTGUARDA_SARGDIA")) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_inicio__lte=dia_30_fim) &
            Q(user__pessoa_vinculada_dispensa_servico__data_hora_fim__gt=dia_30_inicio)))).count()

    if nr_pre_cmdt_guarda_sarg_dia_dia_30 > 0:
        rc_cmdt_guarda_sarg_dia_dia_30 = (nr_pre_cmdt_guarda_sarg_dia_dia_30 / nr_ef_cmdt_guarda_sarg_dia) * 100
    else:
        rc_cmdt_guarda_sarg_dia_dia_30 = 0

    context = {
        'feriados_anuais': feriados_anuais,

        'minimo_graduados': minimo_graduados,
        'minimo_pracas': minimo_pracas,

        'data_convertida': data_convertida,

        'dia_1': dia_1,
        'dia_2': dia_2,
        'dia_3': dia_3,
        'dia_4': dia_4,
        'dia_5': dia_5,
        'dia_6': dia_6,
        'dia_7': dia_7,
        'dia_8': dia_8,
        'dia_9': dia_9,
        'dia_10': dia_10,
        'dia_11': dia_11,
        'dia_12': dia_12,
        'dia_13': dia_13,
        'dia_14': dia_14,
        'dia_15': dia_15,
        'dia_16': dia_16,
        'dia_17': dia_17,
        'dia_18': dia_18,
        'dia_19': dia_19,
        'dia_20': dia_20,
        'dia_21': dia_21,
        'dia_22': dia_22,
        'dia_23': dia_23,
        'dia_24': dia_24,
        'dia_25': dia_25,
        'dia_26': dia_26,
        'dia_27': dia_27,
        'dia_28': dia_28,
        'dia_29': dia_29,
        'dia_30': dia_30,

        'ar_dia_1': ar_dia_1,
        'ar_dia_2': ar_dia_2,
        'ar_dia_3': ar_dia_3,
        'ar_dia_4': ar_dia_4,
        'ar_dia_5': ar_dia_5,
        'ar_dia_6': ar_dia_6,
        'ar_dia_7': ar_dia_7,
        'ar_dia_8': ar_dia_8,
        'ar_dia_9': ar_dia_9,
        'ar_dia_10': ar_dia_10,
        'ar_dia_11': ar_dia_11,
        'ar_dia_12': ar_dia_12,
        'ar_dia_13': ar_dia_13,
        'ar_dia_14': ar_dia_14,
        'ar_dia_15': ar_dia_15,
        'ar_dia_16': ar_dia_16,
        'ar_dia_17': ar_dia_17,
        'ar_dia_18': ar_dia_18,
        'ar_dia_19': ar_dia_19,
        'ar_dia_20': ar_dia_20,
        'ar_dia_21': ar_dia_21,
        'ar_dia_22': ar_dia_22,
        'ar_dia_23': ar_dia_23,
        'ar_dia_24': ar_dia_24,
        'ar_dia_25': ar_dia_25,
        'ar_dia_26': ar_dia_26,
        'ar_dia_27': ar_dia_27,
        'ar_dia_28': ar_dia_28,
        'ar_dia_29': ar_dia_29,
        'ar_dia_30': ar_dia_30,

        'estado_of_sup_ass': estado_of_sup_ass,
        'estado_of_dia': estado_of_dia,
        'estado_grad_dia': estado_grad_dia,
        'estado_cmdt_guarda_sarg_dia': estado_cmdt_guarda_sarg_dia,
        'estado_cmdt_guarda': estado_cmdt_guarda,
        'estado_sarg_dia': estado_sarg_dia,
        'estado_cb_guarda': estado_cb_guarda,
        'estado_cb_dia': estado_cb_dia,
        'estado_pl_guarda': estado_pl_guarda,
        'estado_ref_pl_guarda': estado_ref_pl_guarda,
        'estado_cond_dia': estado_cond_dia,

        'nr_ef_cmdt_guarda_sarg_dia': nr_ef_cmdt_guarda_sarg_dia,
        'nr_pre_cmdt_guarda_sarg_dia_dia_1': nr_pre_cmdt_guarda_sarg_dia_dia_1,
        'rc_cmdt_guarda_sarg_dia_dia_1': rc_cmdt_guarda_sarg_dia_dia_1,
        'nr_pre_cmdt_guarda_sarg_dia_dia_2': nr_pre_cmdt_guarda_sarg_dia_dia_2,
        'rc_cmdt_guarda_sarg_dia_dia_2': rc_cmdt_guarda_sarg_dia_dia_2,
        'nr_pre_cmdt_guarda_sarg_dia_dia_3': nr_pre_cmdt_guarda_sarg_dia_dia_3,
        'rc_cmdt_guarda_sarg_dia_dia_3': rc_cmdt_guarda_sarg_dia_dia_3,
        'nr_pre_cmdt_guarda_sarg_dia_dia_4': nr_pre_cmdt_guarda_sarg_dia_dia_4,
        'rc_cmdt_guarda_sarg_dia_dia_4': rc_cmdt_guarda_sarg_dia_dia_4,
        'nr_pre_cmdt_guarda_sarg_dia_dia_5': nr_pre_cmdt_guarda_sarg_dia_dia_5,
        'rc_cmdt_guarda_sarg_dia_dia_5': rc_cmdt_guarda_sarg_dia_dia_5,
        'nr_pre_cmdt_guarda_sarg_dia_dia_6': nr_pre_cmdt_guarda_sarg_dia_dia_6,
        'rc_cmdt_guarda_sarg_dia_dia_6': rc_cmdt_guarda_sarg_dia_dia_6,
        'nr_pre_cmdt_guarda_sarg_dia_dia_7': nr_pre_cmdt_guarda_sarg_dia_dia_7,
        'rc_cmdt_guarda_sarg_dia_dia_7': rc_cmdt_guarda_sarg_dia_dia_7,
        'nr_pre_cmdt_guarda_sarg_dia_dia_8': nr_pre_cmdt_guarda_sarg_dia_dia_8,
        'rc_cmdt_guarda_sarg_dia_dia_8': rc_cmdt_guarda_sarg_dia_dia_8,
        'nr_pre_cmdt_guarda_sarg_dia_dia_9': nr_pre_cmdt_guarda_sarg_dia_dia_9,
        'rc_cmdt_guarda_sarg_dia_dia_9': rc_cmdt_guarda_sarg_dia_dia_9,
        'nr_pre_cmdt_guarda_sarg_dia_dia_10': nr_pre_cmdt_guarda_sarg_dia_dia_10,
        'rc_cmdt_guarda_sarg_dia_dia_10': rc_cmdt_guarda_sarg_dia_dia_10,
        'nr_pre_cmdt_guarda_sarg_dia_dia_11': nr_pre_cmdt_guarda_sarg_dia_dia_11,
        'rc_cmdt_guarda_sarg_dia_dia_11': rc_cmdt_guarda_sarg_dia_dia_11,
        'nr_pre_cmdt_guarda_sarg_dia_dia_12': nr_pre_cmdt_guarda_sarg_dia_dia_12,
        'rc_cmdt_guarda_sarg_dia_dia_12': rc_cmdt_guarda_sarg_dia_dia_12,
        'nr_pre_cmdt_guarda_sarg_dia_dia_13': nr_pre_cmdt_guarda_sarg_dia_dia_13,
        'rc_cmdt_guarda_sarg_dia_dia_13': rc_cmdt_guarda_sarg_dia_dia_13,
        'nr_pre_cmdt_guarda_sarg_dia_dia_14': nr_pre_cmdt_guarda_sarg_dia_dia_14,
        'rc_cmdt_guarda_sarg_dia_dia_14': rc_cmdt_guarda_sarg_dia_dia_14,
        'nr_pre_cmdt_guarda_sarg_dia_dia_15': nr_pre_cmdt_guarda_sarg_dia_dia_15,
        'rc_cmdt_guarda_sarg_dia_dia_15': rc_cmdt_guarda_sarg_dia_dia_15,
        'nr_pre_cmdt_guarda_sarg_dia_dia_16': nr_pre_cmdt_guarda_sarg_dia_dia_16,
        'rc_cmdt_guarda_sarg_dia_dia_16': rc_cmdt_guarda_sarg_dia_dia_16,
        'nr_pre_cmdt_guarda_sarg_dia_dia_17': nr_pre_cmdt_guarda_sarg_dia_dia_17,
        'rc_cmdt_guarda_sarg_dia_dia_17': rc_cmdt_guarda_sarg_dia_dia_17,
        'nr_pre_cmdt_guarda_sarg_dia_dia_18': nr_pre_cmdt_guarda_sarg_dia_dia_18,
        'rc_cmdt_guarda_sarg_dia_dia_18': rc_cmdt_guarda_sarg_dia_dia_18,
        'nr_pre_cmdt_guarda_sarg_dia_dia_19': nr_pre_cmdt_guarda_sarg_dia_dia_19,
        'rc_cmdt_guarda_sarg_dia_dia_19': rc_cmdt_guarda_sarg_dia_dia_19,
        'nr_pre_cmdt_guarda_sarg_dia_dia_20': nr_pre_cmdt_guarda_sarg_dia_dia_20,
        'rc_cmdt_guarda_sarg_dia_dia_20': rc_cmdt_guarda_sarg_dia_dia_20,
        'nr_pre_cmdt_guarda_sarg_dia_dia_21': nr_pre_cmdt_guarda_sarg_dia_dia_21,
        'rc_cmdt_guarda_sarg_dia_dia_21': rc_cmdt_guarda_sarg_dia_dia_21,
        'nr_pre_cmdt_guarda_sarg_dia_dia_22': nr_pre_cmdt_guarda_sarg_dia_dia_22,
        'rc_cmdt_guarda_sarg_dia_dia_22': rc_cmdt_guarda_sarg_dia_dia_22,
        'nr_pre_cmdt_guarda_sarg_dia_dia_23': nr_pre_cmdt_guarda_sarg_dia_dia_23,
        'rc_cmdt_guarda_sarg_dia_dia_23': rc_cmdt_guarda_sarg_dia_dia_23,
        'nr_pre_cmdt_guarda_sarg_dia_dia_24': nr_pre_cmdt_guarda_sarg_dia_dia_24,
        'rc_cmdt_guarda_sarg_dia_dia_24': rc_cmdt_guarda_sarg_dia_dia_24,
        'nr_pre_cmdt_guarda_sarg_dia_dia_25': nr_pre_cmdt_guarda_sarg_dia_dia_25,
        'rc_cmdt_guarda_sarg_dia_dia_25': rc_cmdt_guarda_sarg_dia_dia_25,
        'nr_pre_cmdt_guarda_sarg_dia_dia_26': nr_pre_cmdt_guarda_sarg_dia_dia_26,
        'rc_cmdt_guarda_sarg_dia_dia_26': rc_cmdt_guarda_sarg_dia_dia_26,
        'nr_pre_cmdt_guarda_sarg_dia_dia_27': nr_pre_cmdt_guarda_sarg_dia_dia_27,
        'rc_cmdt_guarda_sarg_dia_dia_27': rc_cmdt_guarda_sarg_dia_dia_27,
        'nr_pre_cmdt_guarda_sarg_dia_dia_28': nr_pre_cmdt_guarda_sarg_dia_dia_28,
        'rc_cmdt_guarda_sarg_dia_dia_28': rc_cmdt_guarda_sarg_dia_dia_28,
        'nr_pre_cmdt_guarda_sarg_dia_dia_29': nr_pre_cmdt_guarda_sarg_dia_dia_29,
        'rc_cmdt_guarda_sarg_dia_dia_29': rc_cmdt_guarda_sarg_dia_dia_29,
        'nr_pre_cmdt_guarda_sarg_dia_dia_30': nr_pre_cmdt_guarda_sarg_dia_dia_30,
        'rc_cmdt_guarda_sarg_dia_dia_30': rc_cmdt_guarda_sarg_dia_dia_30,

    }
    return render(request, 'gestao/pesquisas/previsao_efetivo/escalas_servico/quantitativo_cmdt_guarda_sarg_dia.html', context)
