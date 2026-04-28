from modulos.gestao.filters import *
from django.shortcuts import redirect
from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404
from modulos.gestao.forms import *
from modulos.gestao.decorators import *
from django.db.models import Sum
from django.db.models import Count
from modulos.administracao.forms import *
from django.utils import timezone
from django.db.models import Q
from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform, login_url='/acesso_negado/')
def em_secform(request):
    feriados_anuais = FeriadosGlobal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        gsf_data_convertida = datetime.strptime(data, "%d/%m/%Y")
        sf_data_convertida = gsf_data_convertida.date()
    else:
        sf_data_convertida = timezone.now().date()

    hoje = timezone.now().date()

    sf_data_convertida_dezembro = sf_data_convertida.month == 12

    formacao = FormacaoEmCurso.objects.all()

    formacoes_a_decorrer = FormacaoEmCurso.objects.filter(
        Q(pfa__data_inicio__lte=hoje) &
        Q(pfa__data_fim__gt=hoje) &
        Q(pfa__estado="Confirmado")
    ).order_by('pfa__data_inicio')

    formacoes_futuras = FormacaoEmCurso.objects.filter(
        Q(pfa__data_inicio__gt=hoje) &
        Q(pfa__estado="Confirmado")
    ).order_by('pfa__data_inicio')

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    dia_1 = sf_data_convertida
    if not dia_1.isoweekday() in (6, 7) and dia_1 not in feriados:
        dia_1_an = 1
    else:
        dia_1_an = 0
    dia_2 = sf_data_convertida + timedelta(days=1)
    if not dia_2.isoweekday() in (6, 7) and dia_2 not in feriados:
        dia_2_an = 1
    else:
        dia_2_an = 0
    dia_3 = sf_data_convertida + timedelta(days=2)
    if not dia_3.isoweekday() in (6, 7) and dia_3 not in feriados:
        dia_3_an = 1
    else:
        dia_3_an = 0
    dia_4 = sf_data_convertida + timedelta(days=3)
    if not dia_4.isoweekday() in (6, 7) and dia_4 not in feriados:
        dia_4_an = 1
    else:
        dia_4_an = 0
    dia_5 = sf_data_convertida + timedelta(days=4)
    if not dia_5.isoweekday() in (6, 7) and dia_5 not in feriados:
        dia_5_an = 1
    else:
        dia_5_an = 0
    dia_6 = sf_data_convertida + timedelta(days=5)
    if not dia_6.isoweekday() in (6, 7) and dia_6 not in feriados:
        dia_6_an = 1
    else:
        dia_6_an = 0
    dia_7 = sf_data_convertida + timedelta(days=6)
    if not dia_7.isoweekday() in (6, 7) and dia_7 not in feriados:
        dia_7_an = 1
    else:
        dia_7_an = 0
    dia_8 = sf_data_convertida + timedelta(days=7)
    if not dia_8.isoweekday() in (6, 7) and dia_8 not in feriados:
        dia_8_an = 1
    else:
        dia_8_an = 0
    dia_9 = sf_data_convertida + timedelta(days=8)
    if not dia_9.isoweekday() in (6, 7) and dia_9 not in feriados:
        dia_9_an = 1
    else:
        dia_9_an = 0
    dia_10 = sf_data_convertida + timedelta(days=9)
    if not dia_10.isoweekday() in (6, 7) and dia_10 not in feriados:
        dia_10_an = 1
    else:
        dia_10_an = 0
    dia_11 = sf_data_convertida + timedelta(days=10)
    if not dia_11.isoweekday() in (6, 7) and dia_11 not in feriados:
        dia_11_an = 1
    else:
        dia_11_an = 0
    dia_12 = sf_data_convertida + timedelta(days=11)
    if not dia_12.isoweekday() in (6, 7) and dia_12 not in feriados:
        dia_12_an = 1
    else:
        dia_12_an = 0
    dia_13 = sf_data_convertida + timedelta(days=12)
    if not dia_13.isoweekday() in (6, 7) and dia_13 not in feriados:
        dia_13_an = 1
    else:
        dia_13_an = 0
    dia_14 = sf_data_convertida + timedelta(days=13)
    if not dia_14.isoweekday() in (6, 7) and dia_14 not in feriados:
        dia_14_an = 1
    else:
        dia_14_an = 0
    dia_15 = sf_data_convertida + timedelta(days=14)
    if not dia_15.isoweekday() in (6, 7) and dia_15 not in feriados:
        dia_15_an = 1
    else:
        dia_15_an = 0
    dia_16 = sf_data_convertida + timedelta(days=15)
    if not dia_16.isoweekday() in (6, 7) and dia_16 not in feriados:
        dia_16_an = 1
    else:
        dia_16_an = 0
    dia_17 = sf_data_convertida + timedelta(days=16)
    if not dia_17.isoweekday() in (6, 7) and dia_17 not in feriados:
        dia_17_an = 1
    else:
        dia_17_an = 0
    dia_18 = sf_data_convertida + timedelta(days=17)
    if not dia_18.isoweekday() in (6, 7) and dia_18 not in feriados:
        dia_18_an = 1
    else:
        dia_18_an = 0
    dia_19 = sf_data_convertida + timedelta(days=18)
    if not dia_19.isoweekday() in (6, 7) and dia_19 not in feriados:
        dia_19_an = 1
    else:
        dia_19_an = 0
    dia_20 = sf_data_convertida + timedelta(days=19)
    if not dia_20.isoweekday() in (6, 7) and dia_20 not in feriados:
        dia_20_an = 1
    else:
        dia_20_an = 0
    dia_21 = sf_data_convertida + timedelta(days=20)
    if not dia_21.isoweekday() in (6, 7) and dia_21 not in feriados:
        dia_21_an = 1
    else:
        dia_21_an = 0
    dia_22 = sf_data_convertida + timedelta(days=21)
    if not dia_22.isoweekday() in (6, 7) and dia_22 not in feriados:
        dia_22_an = 1
    else:
        dia_22_an = 0
    dia_23 = sf_data_convertida + timedelta(days=22)
    if not dia_23.isoweekday() in (6, 7) and dia_23 not in feriados:
        dia_23_an = 1
    else:
        dia_23_an = 0
    dia_24 = sf_data_convertida + timedelta(days=23)
    if not dia_24.isoweekday() in (6, 7) and dia_24 not in feriados:
        dia_24_an = 1
    else:
        dia_24_an = 0
    dia_25 = sf_data_convertida + timedelta(days=24)
    if not dia_25.isoweekday() in (6, 7) and dia_25 not in feriados:
        dia_25_an = 1
    else:
        dia_25_an = 0
    dia_26 = sf_data_convertida + timedelta(days=25)
    if not dia_26.isoweekday() in (6, 7) and dia_26 not in feriados:
        dia_26_an = 1
    else:
        dia_26_an = 0
    dia_27 = sf_data_convertida + timedelta(days=26)
    if not dia_27.isoweekday() in (6, 7) and dia_27 not in feriados:
        dia_27_an = 1
    else:
        dia_27_an = 0
    dia_28 = sf_data_convertida + timedelta(days=27)
    if not dia_28.isoweekday() in (6, 7) and dia_28 not in feriados:
        dia_28_an = 1
    else:
        dia_28_an = 0
    dia_29 = sf_data_convertida + timedelta(days=28)
    if not dia_29.isoweekday() in (6, 7) and dia_29 not in feriados:
        dia_29_an = 1
    else:
        dia_29_an = 0
    dia_30 = sf_data_convertida + timedelta(days=29)
    if not dia_30.isoweekday() in (6, 7) and dia_30 not in feriados:
        dia_30_an = 1
    else:
        dia_30_an = 0
    dia_31 = sf_data_convertida + timedelta(days=30)
    if not dia_31.isoweekday() in (6, 7) and dia_31 not in feriados:
        dia_31_an = 1
    else:
        dia_31_an = 0
    dia_32 = sf_data_convertida + timedelta(days=31)
    if not dia_32.isoweekday() in (6, 7) and dia_32 not in feriados:
        dia_32_an = 1
    else:
        dia_32_an = 0
    dia_33 = sf_data_convertida + timedelta(days=32)
    if not dia_33.isoweekday() in (6, 7) and dia_33 not in feriados:
        dia_33_an = 1
    else:
        dia_33_an = 0
    dia_34 = sf_data_convertida + timedelta(days=33)
    if not dia_34.isoweekday() in (6, 7) and dia_34 not in feriados:
        dia_34_an = 1
    else:
        dia_34_an = 0
    dia_35 = sf_data_convertida + timedelta(days=34)
    if not dia_35.isoweekday() in (6, 7) and dia_35 not in feriados:
        dia_35_an = 1
    else:
        dia_35_an = 0
    dia_36 = sf_data_convertida + timedelta(days=35)
    if not dia_36.isoweekday() in (6, 7) and dia_36 not in feriados:
        dia_36_an = 1
    else:
        dia_36_an = 0
    dia_37 = sf_data_convertida + timedelta(days=36)
    if not dia_37.isoweekday() in (6, 7) and dia_37 not in feriados:
        dia_37_an = 1
    else:
        dia_37_an = 0
    dia_38 = sf_data_convertida + timedelta(days=37)
    if not dia_38.isoweekday() in (6, 7) and dia_38 not in feriados:
        dia_38_an = 1
    else:
        dia_38_an = 0
    dia_39 = sf_data_convertida + timedelta(days=38)
    if not dia_39.isoweekday() in (6, 7) and dia_39 not in feriados:
        dia_39_an = 1
    else:
        dia_39_an = 0
    dia_40 = sf_data_convertida + timedelta(days=39)
    if not dia_40.isoweekday() in (6, 7) and dia_40 not in feriados:
        dia_40_an = 1
    else:
        dia_40_an = 0
    dia_41 = sf_data_convertida + timedelta(days=40)
    if not dia_41.isoweekday() in (6, 7) and dia_41 not in feriados:
        dia_41_an = 1
    else:
        dia_41_an = 0
    dia_42 = sf_data_convertida + timedelta(days=41)
    if not dia_42.isoweekday() in (6, 7) and dia_42 not in feriados:
        dia_42_an = 1
    else:
        dia_42_an = 0
    dia_43 = sf_data_convertida + timedelta(days=42)
    if not dia_43.isoweekday() in (6, 7) and dia_43 not in feriados:
        dia_43_an = 1
    else:
        dia_43_an = 0
    dia_44 = sf_data_convertida + timedelta(days=43)
    if not dia_44.isoweekday() in (6, 7) and dia_44 not in feriados:
        dia_44_an = 1
    else:
        dia_44_an = 0
    dia_45 = sf_data_convertida + timedelta(days=44)
    if not dia_45.isoweekday() in (6, 7) and dia_45 not in feriados:
        dia_45_an = 1
    else:
        dia_45_an = 0
    dia_46 = sf_data_convertida + timedelta(days=45)
    if not dia_46.isoweekday() in (6, 7) and dia_46 not in feriados:
        dia_46_an = 1
    else:
        dia_46_an = 0
    dia_47 = sf_data_convertida + timedelta(days=46)
    if not dia_47.isoweekday() in (6, 7) and dia_47 not in feriados:
        dia_47_an = 1
    else:
        dia_47_an = 0
    dia_48 = sf_data_convertida + timedelta(days=47)
    if not dia_48.isoweekday() in (6, 7) and dia_48 not in feriados:
        dia_48_an = 1
    else:
        dia_48_an = 0
    dia_49 = sf_data_convertida + timedelta(days=48)
    if not dia_49.isoweekday() in (6, 7) and dia_49 not in feriados:
        dia_49_an = 1
    else:
        dia_49_an = 0
    dia_50 = sf_data_convertida + timedelta(days=49)
    if not dia_50.isoweekday() in (6, 7) and dia_50 not in feriados:
        dia_50_an = 1
    else:
        dia_50_an = 0
    dia_51 = sf_data_convertida + timedelta(days=50)
    if not dia_51.isoweekday() in (6, 7) and dia_51 not in feriados:
        dia_51_an = 1
    else:
        dia_51_an = 0
    dia_52 = sf_data_convertida + timedelta(days=51)
    if not dia_52.isoweekday() in (6, 7) and dia_52 not in feriados:
        dia_52_an = 1
    else:
        dia_52_an = 0
    dia_53 = sf_data_convertida + timedelta(days=52)
    if not dia_53.isoweekday() in (6, 7) and dia_53 not in feriados:
        dia_53_an = 1
    else:
        dia_53_an = 0
    dia_54 = sf_data_convertida + timedelta(days=53)
    if not dia_54.isoweekday() in (6, 7) and dia_54 not in feriados:
        dia_54_an = 1
    else:
        dia_54_an = 0
    dia_55 = sf_data_convertida + timedelta(days=54)
    if not dia_55.isoweekday() in (6, 7) and dia_55 not in feriados:
        dia_55_an = 1
    else:
        dia_55_an = 0
    dia_56 = sf_data_convertida + timedelta(days=55)
    if not dia_56.isoweekday() in (6, 7) and dia_56 not in feriados:
        dia_56_an = 1
    else:
        dia_56_an = 0
    dia_57 = sf_data_convertida + timedelta(days=56)
    if not dia_57.isoweekday() in (6, 7) and dia_57 not in feriados:
        dia_57_an = 1
    else:
        dia_57_an = 0
    dia_58 = sf_data_convertida + timedelta(days=57)
    if not dia_58.isoweekday() in (6, 7) and dia_58 not in feriados:
        dia_58_an = 1
    else:
        dia_58_an = 0
    dia_59 = sf_data_convertida + timedelta(days=58)
    if not dia_59.isoweekday() in (6, 7) and dia_59 not in feriados:
        dia_59_an = 1
    else:
        dia_59_an = 0
    dia_60 = sf_data_convertida + timedelta(days=59)
    if not dia_60.isoweekday() in (6, 7) and dia_60 not in feriados:
        dia_60_an = 1
    else:
        dia_60_an = 0

    atividades = FormacaoEmCurso.objects.filter(
        (Q(pfa__data_inicio__lte=dia_1) & Q(pfa__data_fim__gte=dia_1) & Q(pfa__data_fim__lte=dia_60)) |
        ((Q(pfa__data_inicio__gte=dia_1) & Q(pfa__data_inicio__lte=dia_60)) & Q(pfa__data_fim__gte=dia_60)) |
        (Q(pfa__data_inicio__lte=dia_1) & Q(pfa__data_fim__gte=dia_60)) |
        (Q(pfa__data_inicio__gte=dia_1) & Q(pfa__data_inicio__lte=dia_60) & Q(pfa__data_fim__gte=dia_1) & Q(pfa__data_fim__lte=dia_60)) &
        Q(pfa__estado="Confirmado")
    ).order_by('pfa__data_inicio')

    ferias_escolares = FeriasEscolares.objects.filter(
        (Q(data_inicio__lte=dia_1) & Q(data_fim__gte=dia_1) & Q(data_fim__lte=dia_60)) |
        ((Q(data_inicio__gte=dia_1) & Q(data_inicio__lte=dia_60)) & Q(data_fim__gte=dia_60)) |
        (Q(data_inicio__lte=dia_1) & Q(data_fim__gte=dia_60)) |
        (Q(data_inicio__gte=dia_1) & Q(data_inicio__lte=dia_60) & Q(data_fim__gte=dia_1) & Q(data_fim__lte=dia_60))
    ).order_by('data_inicio')

    context = {
        "feriados_anuais": feriados_anuais,
        "hoje": hoje,
        "formacao": formacao,
        "formacoes_a_decorrer": formacoes_a_decorrer,
        "formacoes_futuras": formacoes_futuras,
        "pessoas_vinculadas": pessoas_vinculadas,
        "sf_data_convertida": sf_data_convertida,
        "sf_data_convertida_dezembro": sf_data_convertida_dezembro,
        "ferias_escolares": ferias_escolares,

        "atividades": atividades,
        "dia_1": dia_1,
        "dia_2": dia_2,
        "dia_3": dia_3,
        "dia_4": dia_4,
        "dia_5": dia_5,
        "dia_6": dia_6,
        "dia_7": dia_7,
        "dia_8": dia_8,
        "dia_9": dia_9,
        "dia_10": dia_10,
        "dia_11": dia_11,
        "dia_12": dia_12,
        "dia_13": dia_13,
        "dia_14": dia_14,
        "dia_15": dia_15,
        "dia_16": dia_16,
        "dia_17": dia_17,
        "dia_18": dia_18,
        "dia_19": dia_19,
        "dia_20": dia_20,
        "dia_21": dia_21,
        "dia_22": dia_22,
        "dia_23": dia_23,
        "dia_24": dia_24,
        "dia_25": dia_25,
        "dia_26": dia_26,
        "dia_27": dia_27,
        "dia_28": dia_28,
        "dia_29": dia_29,
        "dia_30": dia_30,
        "dia_31": dia_31,
        "dia_32": dia_32,
        "dia_33": dia_33,
        "dia_34": dia_34,
        "dia_35": dia_35,
        "dia_36": dia_36,
        "dia_37": dia_37,
        "dia_38": dia_38,
        "dia_39": dia_39,
        "dia_40": dia_40,
        "dia_41": dia_41,
        "dia_42": dia_42,
        "dia_43": dia_43,
        "dia_44": dia_44,
        "dia_45": dia_45,
        "dia_46": dia_46,
        "dia_47": dia_47,
        "dia_48": dia_48,
        "dia_49": dia_49,
        "dia_50": dia_50,
        "dia_51": dia_51,
        "dia_52": dia_52,
        "dia_53": dia_53,
        "dia_54": dia_54,
        "dia_55": dia_55,
        "dia_56": dia_56,
        "dia_57": dia_57,
        "dia_58": dia_58,
        "dia_59": dia_59,
        "dia_60": dia_60,
        "dia_1_an": dia_1_an,
        "dia_2_an": dia_2_an,
        "dia_3_an": dia_3_an,
        "dia_4_an": dia_4_an,
        "dia_5_an": dia_5_an,
        "dia_6_an": dia_6_an,
        "dia_7_an": dia_7_an,
        "dia_8_an": dia_8_an,
        "dia_9_an": dia_9_an,
        "dia_10_an": dia_10_an,
        "dia_11_an": dia_11_an,
        "dia_12_an": dia_12_an,
        "dia_13_an": dia_13_an,
        "dia_14_an": dia_14_an,
        "dia_15_an": dia_15_an,
        "dia_16_an": dia_16_an,
        "dia_17_an": dia_17_an,
        "dia_18_an": dia_18_an,
        "dia_19_an": dia_19_an,
        "dia_20_an": dia_20_an,
        "dia_21_an": dia_21_an,
        "dia_22_an": dia_22_an,
        "dia_23_an": dia_23_an,
        "dia_24_an": dia_24_an,
        "dia_25_an": dia_25_an,
        "dia_26_an": dia_26_an,
        "dia_27_an": dia_27_an,
        "dia_28_an": dia_28_an,
        "dia_29_an": dia_29_an,
        "dia_30_an": dia_30_an,
        "dia_31_an": dia_31_an,
        "dia_32_an": dia_32_an,
        "dia_33_an": dia_33_an,
        "dia_34_an": dia_34_an,
        "dia_35_an": dia_35_an,
        "dia_36_an": dia_36_an,
        "dia_37_an": dia_37_an,
        "dia_38_an": dia_38_an,
        "dia_39_an": dia_39_an,
        "dia_40_an": dia_40_an,
        "dia_41_an": dia_41_an,
        "dia_42_an": dia_42_an,
        "dia_43_an": dia_43_an,
        "dia_44_an": dia_44_an,
        "dia_45_an": dia_45_an,
        "dia_46_an": dia_46_an,
        "dia_47_an": dia_47_an,
        "dia_48_an": dia_48_an,
        "dia_49_an": dia_49_an,
        "dia_50_an": dia_50_an,
        "dia_51_an": dia_51_an,
        "dia_52_an": dia_52_an,
        "dia_53_an": dia_53_an,
        "dia_54_an": dia_54_an,
        "dia_55_an": dia_55_an,
        "dia_56_an": dia_56_an,
        "dia_57_an": dia_57_an,
        "dia_58_an": dia_58_an,
        "dia_59_an": dia_59_an,
        "dia_60_an": dia_60_an,
    }

    return render(request, 'gestao/em/secform/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform, login_url='/acesso_negado/')
def em_secform_relatorio_semanal(request):
    feriados_anuais = FeriadosGlobal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        gsf_data_convertida = datetime.strptime(data, "%d/%m/%Y")
        sf_data_convertida = gsf_data_convertida.date()
    else:
        sf_data_convertida = timezone.now().date()

    formandos = FormandosFormacaoEmCurso.objects.all()
    perfis = FormandosPerfil.objects.all()

    if sf_data_convertida.weekday() == 0:
        data_seg = sf_data_convertida
        data_ter = sf_data_convertida + timedelta(days=1)
        data_qua = sf_data_convertida + timedelta(days=2)
        data_qui = sf_data_convertida + timedelta(days=3)
        data_sex = sf_data_convertida + timedelta(days=4)
        data_seg_ps = sf_data_convertida + timedelta(days=7)
        data_ter_ps = sf_data_convertida + timedelta(days=8)
        data_qua_ps = sf_data_convertida + timedelta(days=9)
        data_qui_ps = sf_data_convertida + timedelta(days=10)
        data_sex_ps = sf_data_convertida + timedelta(days=11)

        formacoes_a_decorrer = FormacaoEmCurso.objects.filter(
            (Q(pfa__data_inicio__lte=data_seg) & Q(pfa__data_fim__gt=data_seg) |
             Q(pfa__data_inicio__lte=data_ter) & Q(pfa__data_fim__gt=data_ter) |
             Q(pfa__data_inicio__lte=data_qua) & Q(pfa__data_fim__gt=data_qua) |
             Q(pfa__data_inicio__lte=data_qui) & Q(pfa__data_fim__gt=data_qui) |
             Q(pfa__data_inicio__lte=data_sex) & Q(pfa__data_fim__gt=data_sex)) &
            Q(pfa__estado="Confirmado")
        ).order_by('pfa__data_inicio')

        formacoes_previstas = FormacaoEmCurso.objects.filter(
            (Q(pfa__data_inicio__lte=data_seg_ps) & Q(pfa__data_fim__gt=data_seg_ps) |
             Q(pfa__data_inicio__lte=data_ter_ps) & Q(pfa__data_fim__gt=data_ter_ps) |
             Q(pfa__data_inicio__lte=data_qua_ps) & Q(pfa__data_fim__gt=data_qua_ps) |
             Q(pfa__data_inicio__lte=data_qui_ps) & Q(pfa__data_fim__gt=data_qui_ps) |
             Q(pfa__data_inicio__lte=data_sex_ps) & Q(pfa__data_fim__gt=data_sex_ps)) &
            Q(pfa__estado="Confirmado")
        ).order_by('pfa__data_inicio')

    elif sf_data_convertida.weekday() == 1:
        data_seg = sf_data_convertida - timedelta(days=1)
        data_ter = sf_data_convertida
        data_qua = sf_data_convertida + timedelta(days=1)
        data_qui = sf_data_convertida + timedelta(days=2)
        data_sex = sf_data_convertida + timedelta(days=3)
        data_seg_ps = sf_data_convertida + timedelta(days=6)
        data_ter_ps = sf_data_convertida + timedelta(days=7)
        data_qua_ps = sf_data_convertida + timedelta(days=8)
        data_qui_ps = sf_data_convertida + timedelta(days=9)
        data_sex_ps = sf_data_convertida + timedelta(days=10)

        formacoes_a_decorrer = FormacaoEmCurso.objects.filter(
            (Q(pfa__data_inicio__lte=data_seg) & Q(pfa__data_fim__gt=data_seg) |
             Q(pfa__data_inicio__lte=data_ter) & Q(pfa__data_fim__gt=data_ter) |
             Q(pfa__data_inicio__lte=data_qua) & Q(pfa__data_fim__gt=data_qua) |
             Q(pfa__data_inicio__lte=data_qui) & Q(pfa__data_fim__gt=data_qui) |
             Q(pfa__data_inicio__lte=data_sex) & Q(pfa__data_fim__gt=data_sex)) &
            Q(pfa__estado="Confirmado")
        ).order_by('pfa__data_inicio')

        formacoes_previstas = FormacaoEmCurso.objects.filter(
            (Q(pfa__data_inicio__lte=data_seg_ps) & Q(pfa__data_fim__gt=data_seg_ps) |
             Q(pfa__data_inicio__lte=data_ter_ps) & Q(pfa__data_fim__gt=data_ter_ps) |
             Q(pfa__data_inicio__lte=data_qua_ps) & Q(pfa__data_fim__gt=data_qua_ps) |
             Q(pfa__data_inicio__lte=data_qui_ps) & Q(pfa__data_fim__gt=data_qui_ps) |
             Q(pfa__data_inicio__lte=data_sex_ps) & Q(pfa__data_fim__gt=data_sex_ps)) &
            Q(pfa__estado="Confirmado")
        ).order_by('pfa__data_inicio')

    elif sf_data_convertida.weekday() == 2:
        data_seg = sf_data_convertida - timedelta(days=2)
        data_ter = sf_data_convertida - timedelta(days=1)
        data_qua = sf_data_convertida
        data_qui = sf_data_convertida + timedelta(days=1)
        data_sex = sf_data_convertida + timedelta(days=2)
        data_seg_ps = sf_data_convertida + timedelta(days=5)
        data_ter_ps = sf_data_convertida + timedelta(days=6)
        data_qua_ps = sf_data_convertida + timedelta(days=8)
        data_qui_ps = sf_data_convertida + timedelta(days=8)
        data_sex_ps = sf_data_convertida + timedelta(days=9)

        formacoes_a_decorrer = FormacaoEmCurso.objects.filter(
            (Q(pfa__data_inicio__lte=data_seg) & Q(pfa__data_fim__gt=data_seg) |
             Q(pfa__data_inicio__lte=data_ter) & Q(pfa__data_fim__gt=data_ter) |
             Q(pfa__data_inicio__lte=data_qua) & Q(pfa__data_fim__gt=data_qua) |
             Q(pfa__data_inicio__lte=data_qui) & Q(pfa__data_fim__gt=data_qui) |
             Q(pfa__data_inicio__lte=data_sex) & Q(pfa__data_fim__gt=data_sex)) &
            Q(pfa__estado="Confirmado")
        ).order_by('pfa__data_inicio')

        formacoes_previstas = FormacaoEmCurso.objects.filter(
            (Q(pfa__data_inicio__lte=data_seg_ps) & Q(pfa__data_fim__gt=data_seg_ps) |
             Q(pfa__data_inicio__lte=data_ter_ps) & Q(pfa__data_fim__gt=data_ter_ps) |
             Q(pfa__data_inicio__lte=data_qua_ps) & Q(pfa__data_fim__gt=data_qua_ps) |
             Q(pfa__data_inicio__lte=data_qui_ps) & Q(pfa__data_fim__gt=data_qui_ps) |
             Q(pfa__data_inicio__lte=data_sex_ps) & Q(pfa__data_fim__gt=data_sex_ps)) &
            Q(pfa__estado="Confirmado")
        ).order_by('pfa__data_inicio')

    elif sf_data_convertida.weekday() == 3:
        data_seg = sf_data_convertida - timedelta(days=3)
        data_ter = sf_data_convertida - timedelta(days=2)
        data_qua = sf_data_convertida - timedelta(days=1)
        data_qui = sf_data_convertida
        data_sex = sf_data_convertida + timedelta(days=1)
        data_seg_ps = sf_data_convertida + timedelta(days=4)
        data_ter_ps = sf_data_convertida + timedelta(days=5)
        data_qua_ps = sf_data_convertida + timedelta(days=6)
        data_qui_ps = sf_data_convertida + timedelta(days=7)
        data_sex_ps = sf_data_convertida + timedelta(days=8)

        formacoes_a_decorrer = FormacaoEmCurso.objects.filter(
            (Q(pfa__data_inicio__lte=data_seg) & Q(pfa__data_fim__gt=data_seg) |
             Q(pfa__data_inicio__lte=data_ter) & Q(pfa__data_fim__gt=data_ter) |
             Q(pfa__data_inicio__lte=data_qua) & Q(pfa__data_fim__gt=data_qua) |
             Q(pfa__data_inicio__lte=data_qui) & Q(pfa__data_fim__gt=data_qui) |
             Q(pfa__data_inicio__lte=data_sex) & Q(pfa__data_fim__gt=data_sex)) &
            Q(pfa__estado="Confirmado")
        ).order_by('pfa__data_inicio')

        formacoes_previstas = FormacaoEmCurso.objects.filter(
            (Q(pfa__data_inicio__lte=data_seg_ps) & Q(pfa__data_fim__gt=data_seg_ps) |
             Q(pfa__data_inicio__lte=data_ter_ps) & Q(pfa__data_fim__gt=data_ter_ps) |
             Q(pfa__data_inicio__lte=data_qua_ps) & Q(pfa__data_fim__gt=data_qua_ps) |
             Q(pfa__data_inicio__lte=data_qui_ps) & Q(pfa__data_fim__gt=data_qui_ps) |
             Q(pfa__data_inicio__lte=data_sex_ps) & Q(pfa__data_fim__gt=data_sex_ps)) &
            Q(pfa__estado="Confirmado")
        ).order_by('pfa__data_inicio')

    elif sf_data_convertida.weekday() == 4:
        data_seg = sf_data_convertida - timedelta(days=4)
        data_ter = sf_data_convertida - timedelta(days=3)
        data_qua = sf_data_convertida - timedelta(days=2)
        data_qui = sf_data_convertida - timedelta(days=1)
        data_sex = sf_data_convertida
        data_seg_ps = sf_data_convertida + timedelta(days=3)
        data_ter_ps = sf_data_convertida + timedelta(days=4)
        data_qua_ps = sf_data_convertida + timedelta(days=5)
        data_qui_ps = sf_data_convertida + timedelta(days=6)
        data_sex_ps = sf_data_convertida + timedelta(days=7)

        formacoes_a_decorrer = FormacaoEmCurso.objects.filter(
            (Q(pfa__data_inicio__lte=data_seg) & Q(pfa__data_fim__gt=data_seg) |
             Q(pfa__data_inicio__lte=data_ter) & Q(pfa__data_fim__gt=data_ter) |
             Q(pfa__data_inicio__lte=data_qua) & Q(pfa__data_fim__gt=data_qua) |
             Q(pfa__data_inicio__lte=data_qui) & Q(pfa__data_fim__gt=data_qui) |
             Q(pfa__data_inicio__lte=data_sex) & Q(pfa__data_fim__gt=data_sex)) &
            Q(pfa__estado="Confirmado")
        ).order_by('pfa__data_inicio')

        formacoes_previstas = FormacaoEmCurso.objects.filter(
            (Q(pfa__data_inicio__lte=data_seg_ps) & Q(pfa__data_fim__gt=data_seg_ps) |
             Q(pfa__data_inicio__lte=data_ter_ps) & Q(pfa__data_fim__gt=data_ter_ps) |
             Q(pfa__data_inicio__lte=data_qua_ps) & Q(pfa__data_fim__gt=data_qua_ps) |
             Q(pfa__data_inicio__lte=data_qui_ps) & Q(pfa__data_fim__gt=data_qui_ps) |
             Q(pfa__data_inicio__lte=data_sex_ps) & Q(pfa__data_fim__gt=data_sex_ps)) &
            Q(pfa__estado="Confirmado")
        ).order_by('pfa__data_inicio')

    elif sf_data_convertida.weekday() == 5:
        data_seg = sf_data_convertida - timedelta(days=5)
        data_ter = sf_data_convertida - timedelta(days=4)
        data_qua = sf_data_convertida - timedelta(days=3)
        data_qui = sf_data_convertida - timedelta(days=2)
        data_sex = sf_data_convertida - timedelta(days=1)
        data_seg_ps = sf_data_convertida + timedelta(days=2)
        data_ter_ps = sf_data_convertida + timedelta(days=3)
        data_qua_ps = sf_data_convertida + timedelta(days=4)
        data_qui_ps = sf_data_convertida + timedelta(days=5)
        data_sex_ps = sf_data_convertida + timedelta(days=6)

        formacoes_a_decorrer = FormacaoEmCurso.objects.filter(
            (Q(pfa__data_inicio__lte=data_seg) & Q(pfa__data_fim__gt=data_seg) |
             Q(pfa__data_inicio__lte=data_ter) & Q(pfa__data_fim__gt=data_ter) |
             Q(pfa__data_inicio__lte=data_qua) & Q(pfa__data_fim__gt=data_qua) |
             Q(pfa__data_inicio__lte=data_qui) & Q(pfa__data_fim__gt=data_qui) |
             Q(pfa__data_inicio__lte=data_sex) & Q(pfa__data_fim__gt=data_sex)) &
            Q(pfa__estado="Confirmado")
        ).order_by('pfa__data_inicio')

        formacoes_previstas = FormacaoEmCurso.objects.filter(
            (Q(pfa__data_inicio__lte=data_seg_ps) & Q(pfa__data_fim__gt=data_seg_ps) |
             Q(pfa__data_inicio__lte=data_ter_ps) & Q(pfa__data_fim__gt=data_ter_ps) |
             Q(pfa__data_inicio__lte=data_qua_ps) & Q(pfa__data_fim__gt=data_qua_ps) |
             Q(pfa__data_inicio__lte=data_qui_ps) & Q(pfa__data_fim__gt=data_qui_ps) |
             Q(pfa__data_inicio__lte=data_sex_ps) & Q(pfa__data_fim__gt=data_sex_ps)) &
            Q(pfa__estado="Confirmado")
        ).order_by('pfa__data_inicio')

    elif sf_data_convertida.weekday() == 6:
        data_seg = sf_data_convertida - timedelta(days=6)
        data_ter = sf_data_convertida - timedelta(days=5)
        data_qua = sf_data_convertida - timedelta(days=4)
        data_qui = sf_data_convertida - timedelta(days=3)
        data_sex = sf_data_convertida - timedelta(days=2)
        data_seg_ps = sf_data_convertida + timedelta(days=1)
        data_ter_ps = sf_data_convertida + timedelta(days=2)
        data_qua_ps = sf_data_convertida + timedelta(days=3)
        data_qui_ps = sf_data_convertida + timedelta(days=4)
        data_sex_ps = sf_data_convertida + timedelta(days=5)

        formacoes_a_decorrer = FormacaoEmCurso.objects.filter(
            (Q(pfa__data_inicio__lte=data_seg) & Q(pfa__data_fim__gt=data_seg) |
             Q(pfa__data_inicio__lte=data_ter) & Q(pfa__data_fim__gt=data_ter) |
             Q(pfa__data_inicio__lte=data_qua) & Q(pfa__data_fim__gt=data_qua) |
             Q(pfa__data_inicio__lte=data_qui) & Q(pfa__data_fim__gt=data_qui) |
             Q(pfa__data_inicio__lte=data_sex) & Q(pfa__data_fim__gt=data_sex)) &
            Q(pfa__estado="Confirmado")
        ).order_by('pfa__data_inicio')

        formacoes_previstas = FormacaoEmCurso.objects.filter(
            (Q(pfa__data_inicio__lte=data_seg_ps) & Q(pfa__data_fim__gt=data_seg_ps) |
             Q(pfa__data_inicio__lte=data_ter_ps) & Q(pfa__data_fim__gt=data_ter_ps) |
             Q(pfa__data_inicio__lte=data_qua_ps) & Q(pfa__data_fim__gt=data_qua_ps) |
             Q(pfa__data_inicio__lte=data_qui_ps) & Q(pfa__data_fim__gt=data_qui_ps) |
             Q(pfa__data_inicio__lte=data_sex_ps) & Q(pfa__data_fim__gt=data_sex_ps)) &
            Q(pfa__estado="Confirmado")
        ).order_by('pfa__data_inicio')

    else:

        data_seg = sf_data_convertida
        data_sex = sf_data_convertida
        data_seg_ps = sf_data_convertida
        data_sex_ps = sf_data_convertida

        formacoes_a_decorrer = FormacaoEmCurso.objects.filter(
            Q(pfa__data_inicio__lte=sf_data_convertida) &
            Q(pfa__data_fim__gt=sf_data_convertida) &
            Q(pfa__estado="Confirmado")
        ).order_by('pfa__data_inicio')

        formacoes_previstas = FormacaoEmCurso.objects.filter(
            Q(pfa__data_inicio__lte=sf_data_convertida) &
            Q(pfa__data_fim__gt=sf_data_convertida) &
            Q(pfa__estado="Confirmado")
        ).order_by('pfa__data_inicio')

    hoje = timezone.now().date()

    formacao = FormacaoEmCurso.objects.all()
    ferias_escolares = FeriasEscolares.objects.all()

    data_seg_dezembro = data_seg.month == 12
    data_sex_dezembro = data_sex.month == 12

    data_seg_ps_dezembro = data_seg_ps.month == 12
    data_sex_ps_dezembro = data_sex_ps.month == 12

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome="SecForm") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    context = {
        "data_seg_dezembro": data_seg_dezembro,
        "data_sex_dezembro": data_sex_dezembro,
        "data_seg_ps_dezembro": data_seg_ps_dezembro,
        "data_sex_ps_dezembro": data_sex_ps_dezembro,
        "feriados_anuais": feriados_anuais,
        "hoje": hoje,
        "ferias_escolares": ferias_escolares,
        "formacao": formacao,
        "formandos": formandos,
        "perfis": perfis,
        "formacoes_a_decorrer": formacoes_a_decorrer,
        "formacoes_previstas": formacoes_previstas,
        "pessoas_vinculadas": pessoas_vinculadas,
        "sf_data_convertida": sf_data_convertida,

        "data_seg": data_seg,
        "data_sex": data_sex,
        "data_seg_ps": data_seg_ps,
        "data_sex_ps": data_sex_ps,
    }

    return render(request, 'gestao/em/secform/documentos/relatorio_semanal.html', context)


# FORMAÇÃO

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao(request):
    context = {}
    return render(request, 'gestao/em/secform/formacao/index.html', context)


# FORMAÇÃO - OFERTA FORMATIVA

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_oferta_formativa(request):
    oferta_formativa_ativa = 1
    ofertas_formativas = OfertaFormativa.objects.filter(Q(ativa=True))
    modulos = Modulos.objects.all()

    context = {
        "oferta_formativa_ativa": oferta_formativa_ativa,
        "ofertas_formativas": ofertas_formativas,
        "modulos": modulos,
    }

    return render(request, 'gestao/em/secform/formacao/oferta_formativa/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_oferta_formativa_global(request):
    oferta_formativa_global = 1
    ofertas_formativas = OfertaFormativa.objects.all()
    modulos = Modulos.objects.all()

    context = {
        "oferta_formativa_global": oferta_formativa_global,
        "ofertas_formativas": ofertas_formativas,
        "modulos": modulos,
    }

    return render(request, 'gestao/em/secform/formacao/oferta_formativa/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_oferta_formativa_adicionar(request):
    form = OfertaFormativaForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        form.save_m2m()
        messages.success(request, 'Oferta Formativa adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formacao_oferta_formativa"))

    context = {
        "form": form,
    }

    return render(request, 'gestao/em/secform/formacao/oferta_formativa/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_oferta_formativa_detalhe(request, pk=None):
    oferta = get_object_or_404(OfertaFormativa, id=pk)
    modulos = Modulos.objects.all()

    total_diurno_teoria = Modulos.objects.filter(oferta_formativa_id=pk).aggregate(Sum('tempo_formacao_diurno_teoria'))['tempo_formacao_diurno_teoria__sum'] or 0
    total_diurno_pratica = Modulos.objects.filter(oferta_formativa_id=pk).aggregate(Sum('tempo_formacao_diurno_pratica'))['tempo_formacao_diurno_pratica__sum'] or 0
    total_noturno_teorico = Modulos.objects.filter(oferta_formativa_id=pk).aggregate(Sum('tempo_formacao_noturno_teoria'))['tempo_formacao_noturno_teoria__sum'] or 0
    total_noturno_pratica = Modulos.objects.filter(oferta_formativa_id=pk).aggregate(Sum('tempo_formacao_noturno_pratica'))['tempo_formacao_noturno_pratica__sum'] or 0
    total_nao_presencial = Modulos.objects.filter(oferta_formativa_id=pk).aggregate(Sum('tempo_formacao_nao_presencial'))['tempo_formacao_nao_presencial__sum'] or 0
    total = total_diurno_teoria + total_diurno_pratica + total_noturno_teorico + total_noturno_pratica + total_nao_presencial

    context = {
        "oferta": oferta,
        "modulos": modulos,
        "total_diurno_teoria": total_diurno_teoria,
        "total_diurno_pratica": total_diurno_pratica,
        "total_noturno_teorico": total_noturno_teorico,
        "total_noturno_pratica": total_noturno_pratica,
        "total_nao_presencial": total_nao_presencial,
        "total": total,
    }

    return render(request, 'gestao/em/secform/formacao/oferta_formativa/detalhe.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_oferta_formativa_editar(request, pk=None):
    oferta = get_object_or_404(OfertaFormativa, id=pk)
    form = OfertaFormativaForm(request.POST or None, request.FILES or None, instance=oferta)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        form.save_m2m()
        messages.success(request, 'Oferta Formativa editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formacao_oferta_formativa"))

    context = {
        "form": form,
    }

    return render(request, 'gestao/em/secform/formacao/oferta_formativa/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_oferta_formativa_apagar(request, pk=None):
    oferta_formativa = get_object_or_404(OfertaFormativa, id=pk).delete()
    context = {
        'oferta_formativa': oferta_formativa,
    }
    return HttpResponseRedirect(reverse("em_secform_formacao_oferta_formativa"))


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_oferta_formativa_modulos(request, pk=None):
    oferta = get_object_or_404(OfertaFormativa, id=pk)
    form = OfertaFormativaModulosForm(request.POST or None, request.FILES or None, initial={'oferta_formativa': pk})
    modulos = Modulos.objects.filter(Q(oferta_formativa=pk)).order_by('codigo')

    total_diurno_teoria = Modulos.objects.filter(oferta_formativa_id=pk).aggregate(Sum('tempo_formacao_diurno_teoria'))['tempo_formacao_diurno_teoria__sum'] or 0
    total_diurno_pratica = Modulos.objects.filter(oferta_formativa_id=pk).aggregate(Sum('tempo_formacao_diurno_pratica'))['tempo_formacao_diurno_pratica__sum'] or 0
    total_noturno_teorico = Modulos.objects.filter(oferta_formativa_id=pk).aggregate(Sum('tempo_formacao_noturno_teoria'))['tempo_formacao_noturno_teoria__sum'] or 0
    total_noturno_pratica = Modulos.objects.filter(oferta_formativa_id=pk).aggregate(Sum('tempo_formacao_noturno_pratica'))['tempo_formacao_noturno_pratica__sum'] or 0
    total_nao_presencial = Modulos.objects.filter(oferta_formativa_id=pk).aggregate(Sum('tempo_formacao_nao_presencial'))['tempo_formacao_nao_presencial__sum'] or 0
    total = total_diurno_teoria + total_diurno_pratica + total_noturno_teorico + total_noturno_pratica + total_nao_presencial

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Módulo adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formacao_oferta_formativa_modulos", kwargs={'pk': pk}))

    context = {
        "oferta": oferta,
        "form": form,
        "modulos": modulos,
        "total_diurno_teoria": total_diurno_teoria,
        "total_diurno_pratica": total_diurno_pratica,
        "total_noturno_teorico": total_noturno_teorico,
        "total_noturno_pratica": total_noturno_pratica,
        "total_nao_presencial": total_nao_presencial,
        "total": total,
    }

    return render(request, 'gestao/em/secform/formacao/oferta_formativa/modulos.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_oferta_formativa_modulos_apagar(request, pk=None, pkk=None):
    modulo_apagar = get_object_or_404(Modulos, oferta_formativa_id=pk, id=pkk).delete()
    context = {
        'modulo_apagar': modulo_apagar,
    }
    return HttpResponseRedirect(reverse("em_secform_formacao_oferta_formativa_modulos", kwargs={'pk': pk}))


# FORMAÇÃO - PFA

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_pfa(request):
    pfa = PFA.objects.all().order_by('-ano')
    formacao_em_curso = FormacaoEmCurso.objects.all()

    context = {
        "pfa": pfa,
        "formacao_em_curso": formacao_em_curso
    }
    return render(request, 'gestao/em/secform/formacao/pfa/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_pfa_adicionar(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    form = PFAForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'PFA adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formacao_pfa"))

    context = {
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/em/secform/formacao/pfa/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_pfa_imprimir(request, pk=None):
    pfa = get_object_or_404(PFA, id=pk)
    pfa_cursos = PFACursos.objects.all().order_by('oferta_formativa', 'numero')

    context = {
        "pfa": pfa,
        "pfa_cursos": pfa_cursos,
    }

    return render(request, 'gestao/em/secform/formacao/pfa/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_pfa_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    pfa = get_object_or_404(PFA, id=pk)
    form = PFAForm(request.POST or None, request.FILES or None, instance=pfa)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'PFA editado com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formacao_pfa"))

    context = {
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/em/secform/formacao/pfa/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_pfa_apagar(request, pk=None):
    pfa = get_object_or_404(PFA, id=pk).delete()
    context = {
        'pfa': pfa,
    }
    return HttpResponseRedirect(reverse("em_secform_formacao_pfa"))


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_pfa_cursos(request, pk=None):
    pfa = get_object_or_404(PFA, id=pk)
    form = PFACursosForm(request.POST or None, request.FILES or None, initial={'pfa': pk})
    pfa_cursos = PFACursos.objects.filter(Q(pfa=pk)).order_by('oferta_formativa', 'numero')
    formacao_em_curso = FormacaoEmCurso.objects.all()
    hoje = timezone.now().date()

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Curso adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formacao_pfa_cursos", kwargs={'pk': pk}))

    context = {
        "pfa": pfa,
        "form": form,
        "pfa_cursos": pfa_cursos,
        "formacao_em_curso": formacao_em_curso,
        "hoje": hoje,
    }

    return render(request, 'gestao/em/secform/formacao/pfa/cursos.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_pfa_cursos_editar(request, pk=None, pkk=None):
    editar = 1
    pfa = get_object_or_404(PFA, id=pk)
    pfa_cursos = PFACursos.objects.filter(Q(pfa=pk)).order_by('oferta_formativa', 'numero')
    pfa_curso = get_object_or_404(PFACursos, id=pkk)
    form = PFACursosForm(request.POST or None, request.FILES or None, instance=pfa_curso)
    hoje = timezone.now().date()

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Curso editado com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formacao_pfa_cursos", kwargs={'pk': pk}))

    context = {
        "pfa": pfa,
        "form": form,
        "pfa_cursos": pfa_cursos,
        "editar": editar,
        "hoje": hoje,
    }

    return render(request, 'gestao/em/secform/formacao/pfa/cursos.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_pfa_cursos_apagar(request, pk=None, pkk=None):
    pfa_cursos_apagar = get_object_or_404(PFACursos, pfa_id=pk, id=pkk).delete()
    context = {
        'pfa_cursos_apagar': pfa_cursos_apagar,
    }
    return HttpResponseRedirect(reverse("em_secform_formacao_pfa_cursos", kwargs={'pk': pk}))


# FORMAÇÃO - FORMACAO_EM_CURSO

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso(request):
    hoje = timezone.now().date()

    formacoes_em_curso = FormacaoEmCurso.objects.filter(
        Q(pfa__data_inicio__lte=hoje) &
        Q(pfa__data_fim__gt=hoje)
    ).order_by('codigo_curso')

    formadores = FormacaoEmCursoFormadores.objects.all().order_by('formador_interno__formador__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    context = {
        "formacoes_em_curso": formacoes_em_curso,
        "formadores": formadores,
        "hoje": hoje,
    }

    return render(request, 'gestao/em/secform/formacao/formacao_em_curso/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso_futuros(request):
    formacao_em_curso_futuros = 1
    hoje = timezone.now().date()

    formadores = FormacaoEmCursoFormadores.objects.all().order_by('formador_interno__formador__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    formacoes_em_curso = FormacaoEmCurso.objects.filter(
        Q(pfa__data_inicio__gt=hoje)
    ).order_by('pfa__data_inicio')

    context = {
        "formacoes_em_curso": formacoes_em_curso,
        "formadores": formadores,
        "formacao_em_curso_futuros": formacao_em_curso_futuros,
    }
    return render(request, 'gestao/em/secform/formacao/formacao_em_curso/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso_global(request):
    formacao_em_curso_global = 1
    ano_atual = timezone.now().year

    get_ano = request.GET.get('ano')

    if get_ano != '' and get_ano is not None:
        ano = get_ano
        formacoes_em_curso = FormacaoEmCurso.objects.filter(pfa__pfa__ano=ano).order_by('codigo_curso')
    else:
        ano = int(ano_atual)
        formacoes_em_curso = FormacaoEmCurso.objects.filter(pfa__pfa__ano=ano).order_by('codigo_curso')

    formadores = FormacaoEmCursoFormadores.objects.all().order_by('formador_interno__formador__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    context = {
        "formacoes_em_curso": formacoes_em_curso,
        "formadores": formadores,
        "formacao_em_curso_global": formacao_em_curso_global,
        "ano": ano,
    }
    return render(request, 'gestao/em/secform/formacao/formacao_em_curso/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso_pfa_adicionar(request):
    pfa = 1
    feriados_anuais = FeriadosGlobal.objects.all()

    last = FormacaoEmCurso.objects.order_by('-id').first()
    hoje = timezone.now().date()
    nr_formacao = FormacaoEmCurso.objects.all().count()

    if nr_formacao > 0:
        field_name_numero_ordem_mci1 = 'numero_ordem_mci1'
        obj_numero_ordem_mci1 = FormacaoEmCurso.objects.all().order_by('-numero_ordem_mci1_ano', '-numero_ordem_mci1').first()
        field_object_numero_ordem_mci1 = FormacaoEmCurso._meta.get_field(field_name_numero_ordem_mci1)
        numero_ordem_mci1 = field_object_numero_ordem_mci1.value_from_object(obj_numero_ordem_mci1)
        numero_ordem_mci1_plus_one = numero_ordem_mci1 + 1
    else:
        numero_ordem_mci1_plus_one = 0 + 1

    form = FormacaoEmCursoPFAForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Formação em curso (PFA) adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formacao_formacao_em_curso"))

    context = {
        "pfa": pfa,
        "feriados_anuais": feriados_anuais,
        "form": form,
        "last": last,
        "hoje": hoje,
        "numero_ordem_mci1_plus_one": numero_ordem_mci1_plus_one,
    }

    return render(request, 'gestao/em/secform/formacao/formacao_em_curso/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    formacao_em_curso = get_object_or_404(FormacaoEmCurso, id=pk)
    form = FormacaoEmCursoPFAForm(request.POST or None, request.FILES or None, instance=formacao_em_curso)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Formação em curso editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formacao_formacao_em_curso"))

    context = {
        "feriados_anuais": feriados_anuais,
        "formacao_em_curso": formacao_em_curso,
        "form": form,
    }

    return render(request, 'gestao/em/secform/formacao/formacao_em_curso/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso_formadores(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    formacao = get_object_or_404(FormacaoEmCurso, id=pk)
    modulos = Modulos.objects.all()
    formadores = FormacaoEmCursoFormadores.objects.all().order_by('formador_interno__formador__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    form = FormacaoEmCursoFormadoresForm(request.POST or None, request.FILES or None, initial={'formacao_em_curso': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        form.save_m2m()
        messages.success(request, 'Formador adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formacao_formacao_em_curso_formadores", kwargs={'pk': pk}))

    context = {
        "feriados_anuais": feriados_anuais,
        "formacao": formacao,
        "modulos": modulos,
        "formadores": formadores,
        "form": form,
    }

    return render(request, 'gestao/em/secform/formacao/formacao_em_curso/formadores.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso_formadores_editar(request, pk=None, pkk=None):
    editar = 1
    feriados_anuais = FeriadosGlobal.objects.all()
    formacao = get_object_or_404(FormacaoEmCurso, id=pk)
    formador_editar = get_object_or_404(FormacaoEmCursoFormadores, formacao_em_curso_id=pk, id=pkk)
    modulos = Modulos.objects.all()
    formadores = FormacaoEmCursoFormadores.objects.all().order_by('formador_interno__formador__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    form = FormacaoEmCursoFormadoresForm(request.POST or None, request.FILES or None, instance=formador_editar)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        form.save_m2m()
        messages.success(request, 'Formador editado com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formacao_formacao_em_curso_formadores", kwargs={'pk': pk}))

    context = {
        "editar": editar,
        "feriados_anuais": feriados_anuais,
        "formacao": formacao,
        "modulos": modulos,
        "formadores": formadores,
        "form": form,
    }

    return render(request, 'gestao/em/secform/formacao/formacao_em_curso/formadores.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso_formadores_apagar(request, pk=None, pkk=None):
    formador_apagar = get_object_or_404(FormacaoEmCursoFormadores, formacao_em_curso_id=pk, id=pkk).delete()
    context = {
        'formador_apagar': formador_apagar,
    }
    return HttpResponseRedirect(reverse("em_secform_formacao_formacao_em_curso_formadores", kwargs={'pk': pk}))


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso_imprimir(request, pk=None):
    formacao = get_object_or_404(FormacaoEmCurso, id=pk)
    id_oferta_formativa = FormacaoEmCurso.objects.filter(id=pk).values_list('pfa__oferta_formativa_id', flat=True).first()
    formadores = FormacaoEmCursoFormadores.objects.filter(formacao_em_curso_id=pk)
    modulos = Modulos.objects.all()
    total_diurno_teoria = Modulos.objects.filter(oferta_formativa_id=id_oferta_formativa).aggregate(Sum('tempo_formacao_diurno_teoria'))['tempo_formacao_diurno_teoria__sum'] or 0
    total_diurno_pratica = Modulos.objects.filter(oferta_formativa_id=id_oferta_formativa).aggregate(Sum('tempo_formacao_diurno_pratica'))['tempo_formacao_diurno_pratica__sum'] or 0
    total_noturno_teorico = Modulos.objects.filter(oferta_formativa_id=id_oferta_formativa).aggregate(Sum('tempo_formacao_noturno_teoria'))['tempo_formacao_noturno_teoria__sum'] or 0
    total_noturno_pratica = Modulos.objects.filter(oferta_formativa_id=id_oferta_formativa).aggregate(Sum('tempo_formacao_noturno_pratica'))['tempo_formacao_noturno_pratica__sum'] or 0
    total_nao_presencial = Modulos.objects.filter(oferta_formativa_id=id_oferta_formativa).aggregate(Sum('tempo_formacao_nao_presencial'))['tempo_formacao_nao_presencial__sum'] or 0
    total = total_diurno_teoria + total_diurno_pratica + total_noturno_teorico + total_noturno_pratica + total_nao_presencial

    context = {
        "formacao": formacao,
        "formadores": formadores,

        "modulos": modulos,
        "total_diurno_teoria": total_diurno_teoria,
        "total_diurno_pratica": total_diurno_pratica,
        "total_noturno_teorico": total_noturno_teorico,
        "total_noturno_pratica": total_noturno_pratica,
        "total_nao_presencial": total_nao_presencial,
        "total": total,
    }

    return render(request, 'gestao/em/secform/formacao/formacao_em_curso/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso_apagar(request, pk=None):
    formacao = get_object_or_404(FormacaoEmCurso, id=pk).delete()
    context = {
        'formacao': formacao,
    }
    return HttpResponseRedirect(reverse("em_secform_formacao_formacao_em_curso"))


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso_relatorios_finais_lista(request):
    ano_atual = int(datetime.now().year)
    anos = list(range(2020, ano_atual + 11))
    hoje = timezone.now().date
    ano_atual = timezone.now().year
    get_ano = request.GET.get('get_ano')

    if get_ano and get_ano.isdigit():
        ano_escolhido = int(get_ano)
    else:
        ano_escolhido = ano_atual

    formacoes_em_curso = FormacaoEmCurso.objects.filter(Q(numero_ordem_mci1_ano=ano_escolhido))

    formandos = FormandosFormacaoEmCurso.objects.filter((Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Aumento")))

    context = {
        "ano_escolhido": ano_escolhido,
        "hoje": hoje,
        "anos": anos,
        "formacoes_em_curso": formacoes_em_curso,
        "formandos": formandos,
    }

    return render(request, 'gestao/em/secform/formacao/formacao_em_curso/lista_relatorios_finais.html', context)


# MAPAS CI 1 - LISTA

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso_mapas_ci_1_lista(request):
    ano_atual = int(datetime.now().year)
    anos = list(range(2020, ano_atual + 11))
    hoje = timezone.now().date
    ano_atual = timezone.now().year
    get_ano = request.GET.get('get_ano')

    if get_ano and get_ano.isdigit():
        ano_escolhido = int(get_ano)
    else:
        ano_escolhido = ano_atual

    formacoes_em_curso = FormacaoEmCurso.objects.filter(Q(numero_ordem_mci1_ano=ano_escolhido))

    formandos = FormandosFormacaoEmCurso.objects.filter((Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Aumento")))

    context = {
        "ano_escolhido": ano_escolhido,
        "hoje": hoje,
        "anos": anos,
        "formacoes_em_curso": formacoes_em_curso,
        "formandos": formandos,
    }

    return render(request, 'gestao/em/secform/formacao/formacao_em_curso/lista_mapas_ci_1.html', context)


# MAPAS CI 1 - LISTA

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_formacao_em_curso_mapas_ci_1_lista_global(request):
    lista_global = 1
    formacoes_em_curso = FormacaoEmCurso.objects.all()
    formandos = FormandosFormacaoEmCurso.objects.filter((Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Aumento")))

    context = {
        "formacoes_em_curso": formacoes_em_curso,
        "formandos": formandos,
        "lista_global": lista_global,
    }
    return render(request, 'gestao/em/secform/formacao/formacao_em_curso/lista_mapas_ci_1.html', context)


# HORAS POR FORMADOR

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_horas_de_formacao(request):
    ano_atual = int(datetime.now().year)
    anos = list(range(2020, ano_atual + 11))

    ano_atual = timezone.now().year
    get_ano = request.GET.get('ano')

    if get_ano != '' and get_ano is not None:
        ano = get_ano

    else:
        ano = int(ano_atual)

    formadores_internos = FormadoresInternos.objects.all().order_by('formador__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    formadores_externos = FormadoresExternos.objects.all()
    modulos = FormacaoEmCursoFormadores.objects.filter(Q(ano=ano))

    context = {
        "anos": anos,
        "formadores_internos": formadores_internos,
        "formadores_externos": formadores_externos,
        "modulos": modulos,
        "ano": ano,
    }
    return render(request, 'gestao/em/secform/formacao/formacao_em_curso/horas_de_formacao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_horas_de_formacao_formadores_com_horas(request):
    ano_atual = int(datetime.now().year)
    anos = list(range(2020, ano_atual + 11))

    com_horas = 1
    ano_atual = timezone.now().year
    get_ano = request.GET.get('ano')

    if get_ano != '' and get_ano is not None:
        ano = get_ano

    else:
        ano = int(ano_atual)

    formadores_internos = FormadoresInternos.objects.all().order_by('formador__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    formadores_externos = FormadoresExternos.objects.all()
    modulos = FormacaoEmCursoFormadores.objects.filter(Q(ano=ano))

    context = {
        "anos": anos,
        "com_horas": com_horas,
        "formadores_internos": formadores_internos,
        "formadores_externos": formadores_externos,
        "modulos": modulos,
        "ano": ano,
    }
    return render(request, 'gestao/em/secform/formacao/formacao_em_curso/horas_de_formacao.html', context)


# FORMAÇÃO - ESTÁGIOS E INOPINADOS

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formacao_estagios_e_inopinados(request):
    context = {}
    return render(request, 'gestao/em/secform/formacao/estagios_e_inopinados/index.html', context)


# FORMANDOS

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos(request):
    feriados_anuais = FeriadosGlobal.objects.all()

    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if data != '' and data is not None:
        data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
        data_covertida_so_data = data_convertida.date()
    else:
        data_convertida = timezone.now()
        data_covertida_so_data = timezone.now().date()

    if get_formacao != '' and get_formacao is not None:
        filtro = 1
        formacao_id = int(get_formacao)
        nota_mais_alta = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=get_formacao)).aggregate(Max('classificacao')).get('classificacao__max', 0.00)

        formandos = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=formacao_id) &
            (Q(user__formando_formacao_em_curso__aumento_abate="Aumento") |
             Q(user__formando_formacao_em_curso__aumento_abate__isnull=True) |
             Q(user__formando_formacao_em_curso__aumento_abate=""))
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_nao_vinculados = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(formacao_em_curso_id=formacao_id) &
            (Q(aumento_abate="Aumento") | Q(aumento_abate__isnull=True) | Q(aumento_abate=""))
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')

        formacao_filtrada = FormacaoEmCurso.objects.get(Q(id=formacao_id))

    else:
        filtro = 0
        formacao_id = 0
        nota_mais_alta = 21

        formandos = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(user__formando_formacao_em_curso__aumento_abate="Aumento") |
             Q(user__formando_formacao_em_curso__aumento_abate__isnull=True) |
             Q(user__formando_formacao_em_curso__aumento_abate=""))
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_nao_vinculados = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="Aumento") | Q(aumento_abate__isnull=True) | Q(aumento_abate=""))
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')

        formacao_filtrada = FormacaoEmCurso.objects.filter(Q(id=0))

    if data_convertida.month == 12:
        dec = 1
    else:
        dec = 0

    formandos_filter = FormacaoEmCursoFilter(request.GET, queryset=formandos)

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(conta_administrativa=False) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    pessoas_nao_vinculadas = PessoaNaoVinculada.objects.all()

    context = {
        'pessoas_vinculadas': pessoas_vinculadas,
        'pessoas_nao_vinculadas': pessoas_nao_vinculadas,
        'data_covertida_so_data': data_covertida_so_data,
        'formandos': formandos,
        'formandos_nao_vinculados': formandos_nao_vinculados,
        'data_convertida': data_convertida,
        'formandos_filter': formandos_filter,
        'feriados_anuais': feriados_anuais,
        'dec': dec,
        'formacao_id': formacao_id,
        'filtro': filtro,
        'get_formacao': get_formacao,
        'nota_mais_alta': nota_mais_alta,
        'formacao_filtrada': formacao_filtrada,
    }

    return render(request, 'gestao/em/secform/formandos/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_lista_pessoas(request):
    query = request.GET.get('nim', '').strip()
    pessoa = None

    if query:
        pessoa = PessoaVinculada.objects.filter(user__username__iexact=query).first()

    pessoas_nao_vinculadas = PessoaNaoVinculada.objects.all()

    context = {
        'query': query,
        'pessoa': pessoa,
        'pessoas_nao_vinculadas': pessoas_nao_vinculadas,
    }
    return render(request, 'gestao/em/secform/formandos/lista_pessoas.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_relacao(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if get_formacao != '' and get_formacao is not None:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=get_formacao)).last()
    else:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=0)).last()

    if data != '' and data is not None:
        data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    if data_convertida.month == 12:
        dec = 1
    else:
        dec = 0

    formandos = PessoaVinculada.objects.filter(
        Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    formandos_filter = FormacaoEmCursoFilter(request.GET, queryset=formandos)

    perfis_formandos = FormandosPerfil.objects.all()

    context = {
        'formandos': formandos,
        'perfis_formandos': perfis_formandos,
        'formacao': formacao,
        'data_convertida': data_convertida,
        'formandos_filter': formandos_filter,
        'feriados_anuais': feriados_anuais,
        'dec': dec,
    }

    return render(request, 'gestao/em/secform/formandos/relacao_formandos.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_pauta_classificacao_final(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if get_formacao != '' and get_formacao is not None:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=get_formacao)).last()
    else:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=0)).last()

    if data != '' and data is not None:
        data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    if data_convertida.month == 12:
        dec = 1
    else:
        dec = 0

    formandos = PessoaVinculada.objects.filter(
        Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    formandos_filter = FormacaoEmCursoFilter(request.GET, queryset=formandos)

    context = {
        'formandos': formandos,
        'formacao': formacao,
        'data_convertida': data_convertida,
        'formandos_filter': formandos_filter,
        'feriados_anuais': feriados_anuais,
        'dec': dec,
    }

    return render(request, 'gestao/em/secform/formandos/pauta_classificacao_final.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_relacao_refeicoes(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if get_formacao != '' and get_formacao is not None:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=get_formacao)).last()
        formacao_id = int(get_formacao)
    else:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=0)).last()
        formacao_id = 0

    if data != '' and data is not None:
        data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
        data_convertida_m5 = data_convertida + timedelta(days=4)
        data_false = 1
    else:
        data_convertida = timezone.now()
        data_convertida_m5 = data_convertida + timedelta(days=4)
        data_false = 0

    formandos = PessoaVinculada.objects.filter(
        Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
        Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
        Q(user__formando_formacao_em_curso__formacao_em_curso=formacao_id)
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    context = {
        'formandos': formandos,
        'formacao': formacao,
        'formacao_id': formacao_id,
        'data_convertida': data_convertida,
        'feriados_anuais': feriados_anuais,
        'data_convertida_m5': data_convertida_m5,
        'data_false': data_false,
    }

    return render(request, 'gestao/em/secform/formandos/relacao_refeicoes.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_comunicacao_servico_aproveitamento(request):
    aproveitamento = 1
    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if get_formacao != '' and get_formacao is not None:
        formacao = get_formacao
    else:
        formacao = 0

    if data != '' and data is not None:
        hi_data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
        data_convertida = hi_data_convertida.date()
    else:
        data_convertida = timezone.now()

    formacao = get_object_or_404(FormacaoEmCurso, id=formacao)

    formandos_vinculados = FormandosFormacaoEmCurso.objects.filter(
        Q(formacao_em_curso=formacao) &
        Q(user_nao_vinculado__isnull=True) &
        (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Aumento")) &
        (~Q(user__formando_perfil__tpo=True) and ~Q(user__formando_perfil__cfs=True))
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    context = {
        'aproveitamento': aproveitamento,
        'formacao': formacao,
        'formandos_vinculados': formandos_vinculados,
    }

    return render(request, 'gestao/em/secform/formandos/comunicacao_servico.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_comunicacao_servico_nota_classificativa(request):
    nota_classificativa = 1
    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if get_formacao != '' and get_formacao is not None:
        formacao = get_formacao
    else:
        formacao = 0

    if data != '' and data is not None:
        hi_data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
        data_convertida = hi_data_convertida.date()
    else:
        data_convertida = timezone.now()

    formacao = get_object_or_404(FormacaoEmCurso, id=formacao)

    formandos_vinculados = FormandosFormacaoEmCurso.objects.filter(
        Q(formacao_em_curso=formacao) &
        Q(user_nao_vinculado__isnull=True) &
        (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Aumento")) &
        (~Q(user__formando_perfil__tpo=True) and ~Q(user__formando_perfil__cfs=True))
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    context = {
        'nota_classificativa': nota_classificativa,
        'formacao': formacao,
        'formandos_vinculados': formandos_vinculados,
    }

    return render(request, 'gestao/em/secform/formandos/comunicacao_servico.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_comunicacao_servico_tpo_cfs(request):
    tpo_cfs = 1
    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if get_formacao != '' and get_formacao is not None:
        formacao = get_formacao
    else:
        formacao = 0

    if data != '' and data is not None:
        hi_data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
        data_convertida = hi_data_convertida.date()
    else:
        data_convertida = timezone.now()

    formacao = get_object_or_404(FormacaoEmCurso, id=formacao)

    formandos_vinculados = FormandosFormacaoEmCurso.objects.filter(
        Q(formacao_em_curso=formacao) &
        Q(user_nao_vinculado__isnull=True) &
        (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Aumento")) &
        (Q(user__formando_perfil__cfs=True) | Q(user__formando_perfil__cfs=True))
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    formandos_vinculados_tpo = FormandosFormacaoEmCurso.objects.filter(
        Q(formacao_em_curso=formacao) &
        Q(user_nao_vinculado__isnull=True) &
        (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Aumento")) &
        Q(user__formando_perfil__tpo=True))[:1]

    formandos_vinculados_cfs = FormandosFormacaoEmCurso.objects.filter(
        Q(formacao_em_curso=formacao) &
        Q(user_nao_vinculado__isnull=True) &
        (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Aumento")) &
        Q(user__formando_perfil__cfs=True))[:1]

    perfil_tpo = FormandosPerfil.objects.filter(
        Q(user__formando_formacao_em_curso__formacao_em_curso=formacao) &
        Q(tpo=True)
    )[:1]

    perfil_cfs = FormandosPerfil.objects.filter(
        Q(user__formando_formacao_em_curso__formacao_em_curso=formacao) &
        Q(cfs=True)
    )[:1]

    context = {
        'tpo_cfs': tpo_cfs,
        'formacao': formacao,
        'formandos_vinculados': formandos_vinculados,
        'formandos_vinculados_tpo': formandos_vinculados_tpo,
        'formandos_vinculados_cfs': formandos_vinculados_cfs,
        'perfil_tpo': perfil_tpo,
        'perfil_cfs': perfil_cfs,
    }

    return render(request, 'gestao/em/secform/formandos/comunicacao_servico.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_comunicacao_servico_nota_classificativa_ib(request):
    nota_classificativa = 1
    ibasica = 1
    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if get_formacao != '' and get_formacao is not None:
        formacao = get_formacao
    else:
        formacao = 0

    if data != '' and data is not None:
        hi_data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
        data_convertida = hi_data_convertida.date()
    else:
        data_convertida = timezone.now()

    formacao = get_object_or_404(FormacaoEmCurso, id=formacao)

    formandos_vinculados = FormandosFormacaoEmCurso.objects.filter(
        Q(formacao_em_curso=formacao) &
        Q(user_nao_vinculado__isnull=True) &
        (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Aumento")) &
        (~Q(user__formando_perfil__tpo=True) and ~Q(user__formando_perfil__cfs=True))
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    formandos_vinculados_fim_ib_check = FormandosFormacaoEmCurso.objects.filter(
        Q(formacao_em_curso=formacao) &
        Q(data_fim_ib__isnull=False)
    )

    if formandos_vinculados_fim_ib_check:
        formandos_vinculados_fim_ib = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=formacao) &
            Q(data_fim_ib__isnull=False)
        )[0]
        ib_check = 1
    else:
        formandos_vinculados_fim_ib = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=formacao) &
            Q(data_fim_ib__isnull=False)
        )
        ib_check = 0

    context = {
        'nota_classificativa': nota_classificativa,
        'ibasica': ibasica,
        'formacao': formacao,
        'formandos_vinculados': formandos_vinculados,
        'formandos_vinculados_fim_ib': formandos_vinculados_fim_ib,
        'ib_check': ib_check,
    }

    return render(request, 'gestao/em/secform/formandos/comunicacao_servico.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_comunicacao_servico_nota_classificativa_final(request):
    nota_classificativa = 1
    final = 1
    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if get_formacao != '' and get_formacao is not None:
        formacao = get_formacao
    else:
        formacao = 0

    if data != '' and data is not None:
        hi_data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
        data_convertida = hi_data_convertida.date()
    else:
        data_convertida = timezone.now()

    formacao = get_object_or_404(FormacaoEmCurso, id=formacao)

    formandos_vinculados = FormandosFormacaoEmCurso.objects.filter(
        Q(formacao_em_curso=formacao) &
        Q(user_nao_vinculado__isnull=True) &
        (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Aumento")) &
        (~Q(user__formando_perfil__tpo=True) and ~Q(user__formando_perfil__cfs=True))
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    context = {
        'nota_classificativa': nota_classificativa,
        'final': final,
        'formacao': formacao,
        'formandos_vinculados': formandos_vinculados,
    }

    return render(request, 'gestao/em/secform/formandos/comunicacao_servico.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formacao_mapa_ci1_inicial(request):
    inicial = 1
    feriados_anuais = FeriadosGlobal.objects.all()
    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if get_formacao != '' and get_formacao is not None:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=get_formacao)).last()
    else:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=0)).last()

    if data != '' and data is not None:
        data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    if data_convertida.month == 12:
        dec = 1
    else:
        dec = 0

    formandos = PessoaVinculada.objects.filter(
        Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
        Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    formandos_filter = FormacaoEmCursoFilter(request.GET, queryset=formandos)

    if get_formacao != '' and get_formacao is not None:

        formandos_vinculados = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate")))

        formandos_nao_vinculados = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate")))

        nr_formandos_vinculados = formandos_vinculados.count()
        nr_formandos_nao_vinculados = formandos_nao_vinculados.count()

        nr_total_formandos = nr_formandos_vinculados + nr_formandos_nao_vinculados

        # PAGINAÇÃO

        formandos_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[:20]

        formandos_nao_vinculados_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[:20]

        formandos_pag_2 = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[20:40]

        formandos_pag_3 = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[40:60]

        formandos_pag_4 = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[60:80]

        formandos_pag_5 = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[80:100]

        formandos_pag_6 = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[100:120]

        linhas_extra_pag_1 = 20 - formandos_pag_1.count() - formandos_nao_vinculados_pag_1.count()
        loop_linhas_extra_pag_1 = range(1, linhas_extra_pag_1)
        linhas_extra_pag_2 = 20 - formandos_pag_2.count()
        loop_linhas_extra_pag_2 = range(1, linhas_extra_pag_2)
        linhas_extra_pag_3 = 20 - formandos_pag_3.count()
        loop_linhas_extra_pag_3 = range(1, linhas_extra_pag_3)
        linhas_extra_pag_4 = 20 - formandos_pag_4.count()
        loop_linhas_extra_pag_4 = range(1, linhas_extra_pag_4)
        linhas_extra_pag_5 = 20 - formandos_pag_5.count()
        loop_linhas_extra_pag_5 = range(1, linhas_extra_pag_5)
        linhas_extra_pag_6 = 20 - formandos_pag_6.count()
        loop_linhas_extra_pag_6 = range(1, linhas_extra_pag_6)

        if nr_total_formandos > 20:
            pag_2 = 1
        else:
            pag_2 = 0

        if nr_total_formandos > 40:
            pag_3 = 1
        else:
            pag_3 = 0

        if nr_total_formandos > 60:
            pag_4 = 1
        else:
            pag_4 = 0

        if nr_total_formandos > 80:
            pag_5 = 1
        else:
            pag_5 = 0

        if nr_total_formandos > 100:
            pag_6 = 1
        else:
            pag_6 = 0

        # CONTAGENS

        oficiais = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        instrutores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        monitores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        professores = FormacaoEmCursoFormadores.objects.filter(Q(formacao_em_curso=get_formacao) & Q(formador_externo_id__isnull=False)).annotate(Count('formador_externo_id', distinct=True)).count()
        professores_oficiais = professores + oficiais

        qp = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QP") & Q(formacao_em_curso=get_formacao)).count()
        qpce = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QPCE") & Q(formacao_em_curso=get_formacao)).count()
        rc = FormandosFormacaoEmCurso.objects.filter((Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC") | Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV")) & Q(formacao_em_curso=get_formacao)).count()

        fonte_exercito = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Exército") & Q(formacao_em_curso=get_formacao)).count()
        fonte_forca_aerea = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Força Aérea") & Q(formacao_em_curso=get_formacao)).count()
        fonte_marinha = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Marinha") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gnr = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GNR") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gf = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GF") & Q(formacao_em_curso=get_formacao)).count()
        fonte_psp = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="PSP") & Q(formacao_em_curso=get_formacao)).count()

        nr_formandos_oficiais_exercito = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__formando_perfil__ramo_fonte="Exército") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_oficiais_mar = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__formando_perfil__ramo_fonte="Marinha") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_oficiais_fa = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__formando_perfil__ramo_fonte="Força Aérea") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_sargentos_exercito = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__formando_perfil__ramo_fonte="Exército") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_sargentos_mar = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__formando_perfil__ramo_fonte="Marinha") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_sargentos_fa = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__formando_perfil__ramo_fonte="Força Aérea") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_pracas_exercito = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__formando_perfil__ramo_fonte="Exército") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_pracas_mar = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__formando_perfil__ramo_fonte="Marinha") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_pracas_fa = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__formando_perfil__ramo_fonte="Força Aérea") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_gnr = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__ramo_fonte="GNR") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_gf = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__ramo_fonte="GF") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_psp = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__ramo_fonte="PSP") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_inf = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="INF") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_art = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="ART") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_cav = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="CAV") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_eng = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="ENG") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_tm = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="TM") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_admmil = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="ADM MIL") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_ssaude = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="S.SÁUDE") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_smat = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="S.MAT") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_sge = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="SGE") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_bfanf = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="BFANF") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_pq = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="PQ") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_pessec = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="PESSEC") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_rc = FormandosFormacaoEmCurso.objects.filter(
            (Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC") |
             Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV")) &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_vinculados_civis = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_nao_vinculados_civis = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).count()

        nr_formandos_civis = nr_formandos_vinculados_civis + nr_formandos_nao_vinculados_civis

    else:

        formandos_vinculados = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate")))

        formandos_nao_vinculados = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate")))

        nr_formandos_vinculados = formandos_vinculados.count()
        nr_formandos_nao_vinculados = formandos_nao_vinculados.count()

        nr_total_formandos = nr_formandos_vinculados + nr_formandos_nao_vinculados

        # PAGINAÇÃO

        formandos_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[:20]

        formandos_nao_vinculados_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[:20]

        formandos_pag_2 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[20:40]

        formandos_pag_3 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[40:60]

        formandos_pag_4 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[60:80]

        formandos_pag_5 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[80:100]

        formandos_pag_6 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate"))).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[100:120]

        nr_formandos_oficiais_exercito = ""
        nr_formandos_sargentos_exercito = ""
        nr_formandos_pracas_exercito = ""
        nr_formandos_oficiais_fa = ""
        nr_formandos_sargentos_fa = ""
        nr_formandos_pracas_fa = ""
        nr_formandos_oficiais_mar = ""
        nr_formandos_sargentos_mar = ""
        nr_formandos_pracas_mar = ""
        nr_formandos_gnr = ""
        nr_formandos_gf = ""
        nr_formandos_psp = ""

        nr_formandos_inf = ""
        nr_formandos_art = ""
        nr_formandos_cav = ""
        nr_formandos_eng = ""
        nr_formandos_tm = ""
        nr_formandos_admmil = ""
        nr_formandos_ssaude = ""
        nr_formandos_smat = ""
        nr_formandos_sge = ""
        nr_formandos_bfanf = ""
        nr_formandos_pq = ""
        nr_formandos_pessec = ""

        nr_formandos_rc = ""
        nr_formandos_civis = ""
        nr_total_formandos = ""

        professores_oficiais = ""
        instrutores = ""
        monitores = ""

        qp = ""
        qpce = ""
        rc = ""

        fonte_exercito = ""
        fonte_forca_aerea = ""
        fonte_marinha = ""
        fonte_gnr = ""
        fonte_gf = ""
        fonte_psp = ""

        pag_2 = 0
        pag_3 = 0
        pag_4 = 0
        pag_5 = 0
        pag_6 = 0

        loop_linhas_extra_pag_1 = 0
        loop_linhas_extra_pag_2 = 0
        loop_linhas_extra_pag_3 = 0
        loop_linhas_extra_pag_4 = 0
        loop_linhas_extra_pag_5 = 0
        loop_linhas_extra_pag_6 = 0

    if get_formacao != '' and get_formacao is not None:
        fme = FormacaoEmCurso.objects.get(id=get_formacao)
        fmc_pfa_id = fme.pfa_id
        pfac = PFACursos.objects.get(id=fmc_pfa_id)
        pfac_of_id = pfac.oferta_formativa_id
    else:
        pfac_of_id = 0

    total_horas_diurno_teoria = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_diurno_teoria'))['tempo_formacao_diurno_teoria__sum'] or 0
    total_horas_diurno_pratica = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_diurno_pratica'))['tempo_formacao_diurno_pratica__sum'] or 0
    total_horas_noturno_teorico = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_noturno_teoria'))['tempo_formacao_noturno_teoria__sum'] or 0
    total_horas_noturno_pratica = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_noturno_pratica'))['tempo_formacao_noturno_pratica__sum'] or 0
    total_horas_nao_presencial = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_nao_presencial'))['tempo_formacao_nao_presencial__sum'] or 0
    total_horas = total_horas_diurno_teoria + total_horas_diurno_pratica + total_horas_noturno_teorico + total_horas_noturno_pratica + total_horas_nao_presencial

    perfis = FormandosPerfil.objects.all()

    context = {
        'inicial': inicial,
        'formandos': formandos,
        'formacao': formacao,
        'data_convertida': data_convertida,
        'formandos_filter': formandos_filter,
        'feriados_anuais': feriados_anuais,
        'dec': dec,
        'perfis': perfis,

        'nr_formandos_oficiais_exercito': nr_formandos_oficiais_exercito,
        'nr_formandos_sargentos_exercito': nr_formandos_sargentos_exercito,
        'nr_formandos_pracas_exercito': nr_formandos_pracas_exercito,
        'nr_formandos_oficiais_fa': nr_formandos_oficiais_fa,
        'nr_formandos_sargentos_fa': nr_formandos_sargentos_fa,
        'nr_formandos_pracas_fa': nr_formandos_pracas_fa,
        'nr_formandos_oficiais_mar': nr_formandos_oficiais_mar,
        'nr_formandos_sargentos_mar': nr_formandos_sargentos_mar,
        'nr_formandos_pracas_mar': nr_formandos_pracas_mar,
        'nr_formandos_gnr': nr_formandos_gnr,
        'nr_formandos_gf': nr_formandos_gf,
        'nr_formandos_psp': nr_formandos_psp,
        'nr_formandos_rc': nr_formandos_rc,
        'nr_formandos_civis': nr_formandos_civis,

        'nr_formandos_inf': nr_formandos_inf,
        'nr_formandos_art': nr_formandos_art,
        'nr_formandos_cav': nr_formandos_cav,
        'nr_formandos_eng': nr_formandos_eng,
        'nr_formandos_tm': nr_formandos_tm,
        'nr_formandos_admmil': nr_formandos_admmil,
        'nr_formandos_ssaude': nr_formandos_ssaude,
        'nr_formandos_smat': nr_formandos_smat,
        'nr_formandos_sge': nr_formandos_sge,
        'nr_formandos_bfanf': nr_formandos_bfanf,
        'nr_formandos_pq': nr_formandos_pq,
        'nr_formandos_pessec': nr_formandos_pessec,

        'nr_total_formandos': nr_total_formandos,

        'total_horas': total_horas,
        'professores_oficiais': professores_oficiais,
        'instrutores': instrutores,
        'monitores': monitores,

        'qp': qp,
        'qpce': qpce,
        'rc': rc,

        'fonte_exercito': fonte_exercito,
        'fonte_forca_aerea': fonte_forca_aerea,
        'fonte_marinha': fonte_marinha,
        'fonte_gnr': fonte_gnr,
        'fonte_gf': fonte_gf,
        'fonte_psp': fonte_psp,

        'formandos_pag_1': formandos_pag_1,
        'formandos_nao_vinculados_pag_1': formandos_nao_vinculados_pag_1,
        'formandos_pag_2': formandos_pag_2,
        'formandos_pag_3': formandos_pag_3,
        'formandos_pag_4': formandos_pag_4,
        'formandos_pag_5': formandos_pag_5,
        'formandos_pag_6': formandos_pag_6,

        'pag_2': pag_2,
        'pag_3': pag_3,
        'pag_4': pag_4,
        'pag_5': pag_5,
        'pag_6': pag_6,

        'loop_linhas_extra_pag_1': loop_linhas_extra_pag_1,
        'loop_linhas_extra_pag_2': loop_linhas_extra_pag_2,
        'loop_linhas_extra_pag_3': loop_linhas_extra_pag_3,
        'loop_linhas_extra_pag_4': loop_linhas_extra_pag_4,
        'loop_linhas_extra_pag_5': loop_linhas_extra_pag_5,
        'loop_linhas_extra_pag_6': loop_linhas_extra_pag_6,

    }

    return render(request, 'gestao/em/secform/formandos/mapa_ci_1.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formacao_mapa_ci1_final(request):
    final = 1
    feriados_anuais = FeriadosGlobal.objects.all()
    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if get_formacao != '' and get_formacao is not None:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=get_formacao)).last()
    else:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=0)).last()

    if data != '' and data is not None:
        data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    if data_convertida.month == 12:
        dec = 1
    else:
        dec = 0

    formandos = PessoaVinculada.objects.filter(
        Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
        Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    formandos_filter = FormacaoEmCursoFilter(request.GET, queryset=formandos)

    if get_formacao != '' and get_formacao is not None:

        formandos_vinculados = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate")))

        formandos_nao_vinculados = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate")))

        nr_formandos_vinculados = formandos_vinculados.count()
        nr_formandos_nao_vinculados = formandos_nao_vinculados.count()

        nr_total_formandos = nr_formandos_vinculados + nr_formandos_nao_vinculados

        # CONTAGENS

        oficiais = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        instrutores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        monitores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        professores = FormacaoEmCursoFormadores.objects.filter(Q(formacao_em_curso=get_formacao) & Q(formador_externo_id__isnull=False)).annotate(Count('formador_externo_id', distinct=True)).count()
        professores_oficiais = professores + oficiais

        qp = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QP") & Q(formacao_em_curso=get_formacao)).count()
        qpce = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QPCE") & Q(formacao_em_curso=get_formacao)).count()
        rc = FormandosFormacaoEmCurso.objects.filter((Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC") | Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV")) & Q(formacao_em_curso=get_formacao)).count()

        fonte_exercito = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Exército") & Q(formacao_em_curso=get_formacao)).count()
        fonte_forca_aerea = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Força Aérea") & Q(formacao_em_curso=get_formacao)).count()
        fonte_marinha = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Marinha") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gnr = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GNR") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gf = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GF") & Q(formacao_em_curso=get_formacao)).count()
        fonte_psp = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="PSP") & Q(formacao_em_curso=get_formacao)).count()

        nr_formandos_oficiais_exercito = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__formando_perfil__ramo_fonte="Exército") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_oficiais_mar = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__formando_perfil__ramo_fonte="Marinha") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_oficiais_fa = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__formando_perfil__ramo_fonte="Força Aérea") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_sargentos_exercito = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__formando_perfil__ramo_fonte="Exército") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_sargentos_mar = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__formando_perfil__ramo_fonte="Marinha") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_sargentos_fa = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__formando_perfil__ramo_fonte="Força Aérea") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pracas_exercito = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__formando_perfil__ramo_fonte="Exército") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pracas_mar = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__formando_perfil__ramo_fonte="Marinha") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pracas_fa = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__formando_perfil__ramo_fonte="Força Aérea") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_gnr = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__ramo_fonte="GNR") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_gf = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__ramo_fonte="GF") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_psp = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__ramo_fonte="PSP") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_inf = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="INF") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_art = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="ART") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_cav = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="CAV") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_eng = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="ENG") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_tm = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="TM") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_admmil = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="ADM MIL") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_ssaude = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="S.SÁUDE") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_smat = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="S.MAT") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_sge = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="SGE") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_bfanf = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="BFANF") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pq = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="PQ") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pessec = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="PESSEC") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_rc = FormandosFormacaoEmCurso.objects.filter(
            (Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC") |
             Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV")) &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_vinculados_civis = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_nao_vinculados_civis = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_civis = nr_formandos_vinculados_civis + nr_formandos_nao_vinculados_civis

        nr_formandos_vinculados_aumentos = FormandosFormacaoEmCurso.objects.filter(
            Q(aumento_abate="Aumento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_nao_vinculados_aumentos = FormandosFormacaoEmCurso.objects.filter(
            Q(aumento_abate="Aumento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_total_formandos_aumentos = nr_formandos_vinculados_aumentos + nr_formandos_nao_vinculados_aumentos

        nr_formandos_vinculados_abates = FormandosFormacaoEmCurso.objects.filter(
            Q(aumento_abate="Abate") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_nao_vinculados_abates = FormandosFormacaoEmCurso.objects.filter(
            Q(aumento_abate="Abate") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_total_formandos_abates = nr_formandos_vinculados_abates + nr_formandos_nao_vinculados_abates

        nr_formandos_soma = nr_total_formandos + nr_total_formandos_aumentos - nr_total_formandos_abates

        nr_total_formandos_vinculados_com_aproveitamento = FormandosFormacaoEmCurso.objects.filter(
            Q(aproveitamento="Com Aproveitamento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            ~Q(aumento_abate="Abate")
        ).count()

        nr_total_formandos_nao_vinculados_com_aproveitamento = FormandosFormacaoEmCurso.objects.filter(
            Q(aproveitamento="Com Aproveitamento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            ~Q(aumento_abate="Abate")
        ).count()

        nr_total_formandos_com_aproveitamento = nr_total_formandos_vinculados_com_aproveitamento + nr_total_formandos_nao_vinculados_com_aproveitamento

        nr_total_formandos_vinculados_sem_aproveitamento = FormandosFormacaoEmCurso.objects.filter(
            Q(aproveitamento="Sem Aproveitamento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_total_formandos_nao_vinculados_sem_aproveitamento = FormandosFormacaoEmCurso.objects.filter(
            Q(aproveitamento="Sem Aproveitamento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_total_formandos_sem_aproveitamento = nr_total_formandos_vinculados_sem_aproveitamento + nr_total_formandos_nao_vinculados_sem_aproveitamento

        formandos_com_ap_pag_1 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[:20]

        formandos_nao_vinculados_com_ap_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso=get_formacao) &
            Q(aproveitamento="Com Aproveitamento")
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[:20]

        formandos_com_ap_pag_2 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[20:40]

        formandos_com_ap_pag_3 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[40:60]

        formandos_com_ap_pag_4 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[60:80]

        formandos_com_ap_pag_5 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[80:100]

        formandos_com_ap_pag_6 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[100:120]

        linhas_extra_com_ap_pag_1 = 20 - formandos_com_ap_pag_1.count() - formandos_nao_vinculados_com_ap_pag_1.count()
        loop_linhas_extra_com_ap_pag_1 = range(1, linhas_extra_com_ap_pag_1)
        linhas_extra_com_ap_pag_2 = 20 - formandos_com_ap_pag_2.count()
        loop_linhas_extra_com_ap_pag_2 = range(1, linhas_extra_com_ap_pag_2)
        linhas_extra_com_ap_pag_3 = 20 - formandos_com_ap_pag_3.count()
        loop_linhas_extra_com_ap_pag_3 = range(1, linhas_extra_com_ap_pag_3)
        linhas_extra_com_ap_pag_4 = 20 - formandos_com_ap_pag_4.count()
        loop_linhas_extra_com_ap_pag_4 = range(1, linhas_extra_com_ap_pag_4)
        linhas_extra_com_ap_pag_5 = 20 - formandos_com_ap_pag_5.count()
        loop_linhas_extra_com_ap_pag_5 = range(1, linhas_extra_com_ap_pag_5)
        linhas_extra_com_ap_pag_6 = 20 - formandos_com_ap_pag_6.count()
        loop_linhas_extra_com_ap_pag_6 = range(1, linhas_extra_com_ap_pag_6)

        formandos_sem_ap_pag_1 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[:20]

        formandos_nao_vinculados_sem_ap_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso=get_formacao) &
            Q(aproveitamento="Sem Aproveitamento")
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[:20]

        formandos_sem_ap_pag_2 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[20:40]

        formandos_sem_ap_pag_3 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[40:60]

        formandos_sem_ap_pag_4 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[60:80]

        formandos_sem_ap_pag_5 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[80:100]

        formandos_sem_ap_pag_6 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[100:120]

        linhas_extra_sem_ap_pag_1 = 20 - formandos_sem_ap_pag_1.count() - formandos_nao_vinculados_sem_ap_pag_1.count()
        loop_linhas_extra_sem_ap_pag_1 = range(1, linhas_extra_sem_ap_pag_1)
        linhas_extra_sem_ap_pag_2 = 20 - formandos_sem_ap_pag_2.count()
        loop_linhas_extra_sem_ap_pag_2 = range(1, linhas_extra_sem_ap_pag_2)
        linhas_extra_sem_ap_pag_3 = 20 - formandos_sem_ap_pag_3.count()
        loop_linhas_extra_sem_ap_pag_3 = range(1, linhas_extra_sem_ap_pag_3)
        linhas_extra_sem_ap_pag_4 = 20 - formandos_sem_ap_pag_4.count()
        loop_linhas_extra_sem_ap_pag_4 = range(1, linhas_extra_sem_ap_pag_4)
        linhas_extra_sem_ap_pag_5 = 20 - formandos_sem_ap_pag_5.count()
        loop_linhas_extra_sem_ap_pag_5 = range(1, linhas_extra_sem_ap_pag_5)
        linhas_extra_sem_ap_pag_6 = 20 - formandos_sem_ap_pag_6.count()
        loop_linhas_extra_sem_ap_pag_6 = range(1, linhas_extra_sem_ap_pag_6)

        if nr_total_formandos_com_aproveitamento > 20:
            pag_com_ap_2 = 1
        else:
            pag_com_ap_2 = 0

        if nr_total_formandos_com_aproveitamento > 40:
            pag_com_ap_3 = 1
        else:
            pag_com_ap_3 = 0

        if nr_total_formandos_com_aproveitamento > 60:
            pag_com_ap_4 = 1
        else:
            pag_com_ap_4 = 0

        if nr_total_formandos_com_aproveitamento > 80:
            pag_com_ap_5 = 1
        else:
            pag_com_ap_5 = 0

        if nr_total_formandos_com_aproveitamento > 100:
            pag_com_ap_6 = 1
        else:
            pag_com_ap_6 = 0

        if nr_total_formandos_sem_aproveitamento > 20:
            pag_sem_ap_2 = 1
        else:
            pag_sem_ap_2 = 0

        if nr_total_formandos_sem_aproveitamento > 40:
            pag_sem_ap_3 = 1
        else:
            pag_sem_ap_3 = 0

        if nr_total_formandos_sem_aproveitamento > 60:
            pag_sem_ap_4 = 1
        else:
            pag_sem_ap_4 = 0

        if nr_total_formandos_sem_aproveitamento > 80:
            pag_sem_ap_5 = 1
        else:
            pag_sem_ap_5 = 0

        if nr_total_formandos_sem_aproveitamento > 100:
            pag_sem_ap_6 = 1
        else:
            pag_sem_ap_6 = 0

        oficiais = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        instrutores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        monitores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        professores = FormacaoEmCursoFormadores.objects.filter(Q(formacao_em_curso=get_formacao) & Q(formador_externo_id__isnull=False)).annotate(Count('formador_externo_id', distinct=True)).count()
        professores_oficiais = professores + oficiais

        qp = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QP") & Q(formacao_em_curso=get_formacao)).count()
        qpce = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QPCE") & Q(formacao_em_curso=get_formacao)).count()
        rc = FormandosFormacaoEmCurso.objects.filter((Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC") | Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV")) & Q(formacao_em_curso=get_formacao)).count()

        fonte_exercito = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Exército") & Q(formacao_em_curso=get_formacao)).count()
        fonte_forca_aerea = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Força Aérea") & Q(formacao_em_curso=get_formacao)).count()
        fonte_marinha = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Marinha") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gnr = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GNR") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gf = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GF") & Q(formacao_em_curso=get_formacao)).count()
        fonte_psp = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="PSP") & Q(formacao_em_curso=get_formacao)).count()

    else:
        nr_total_formandos_com_aproveitamento = 0
        nr_total_formandos_sem_aproveitamento = 0

        nr_formandos_oficiais_exercito = 0
        nr_formandos_sargentos_exercito = 0
        nr_formandos_pracas_exercito = 0
        nr_formandos_oficiais_fa = 0
        nr_formandos_sargentos_fa = 0
        nr_formandos_pracas_fa = 0
        nr_formandos_oficiais_mar = 0
        nr_formandos_sargentos_mar = 0
        nr_formandos_pracas_mar = 0
        nr_formandos_gnr = 0
        nr_formandos_gf = 0
        nr_formandos_psp = 0

        nr_formandos_inf = 0
        nr_formandos_art = 0
        nr_formandos_cav = 0
        nr_formandos_eng = 0
        nr_formandos_tm = 0
        nr_formandos_admmil = 0
        nr_formandos_ssaude = 0
        nr_formandos_smat = 0
        nr_formandos_sge = 0
        nr_formandos_bfanf = 0
        nr_formandos_pq = 0
        nr_formandos_pessec = 0

        nr_formandos_rc = 0
        nr_formandos_civis = 0
        nr_total_formandos = 0
        professores_oficiais = 0
        instrutores = 0
        monitores = 0

        qp = 0
        qpce = 0
        rc = 0

        fonte_exercito = 0
        fonte_forca_aerea = 0
        fonte_marinha = 0
        fonte_gnr = 0
        fonte_gf = 0
        fonte_psp = 0

        nr_total_formandos_aumentos = 0
        nr_total_formandos_abates = 0
        nr_formandos_soma = 0

        pag_com_ap_2 = 0
        pag_com_ap_3 = 0
        pag_com_ap_4 = 0
        pag_com_ap_5 = 0
        pag_com_ap_6 = 0

        pag_sem_ap_2 = 0
        pag_sem_ap_3 = 0
        pag_sem_ap_4 = 0
        pag_sem_ap_5 = 0
        pag_sem_ap_6 = 0

        loop_linhas_extra_com_ap_pag_1 = 0
        loop_linhas_extra_com_ap_pag_2 = 0
        loop_linhas_extra_com_ap_pag_3 = 0
        loop_linhas_extra_com_ap_pag_4 = 0
        loop_linhas_extra_com_ap_pag_5 = 0
        loop_linhas_extra_com_ap_pag_6 = 0

        loop_linhas_extra_sem_ap_pag_1 = 0
        loop_linhas_extra_sem_ap_pag_2 = 0
        loop_linhas_extra_sem_ap_pag_3 = 0
        loop_linhas_extra_sem_ap_pag_4 = 0
        loop_linhas_extra_sem_ap_pag_5 = 0
        loop_linhas_extra_sem_ap_pag_6 = 0

        formandos_com_ap_pag_1 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_nao_vinculados_com_ap_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(aproveitamento="Com Aproveitamento")
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')

        formandos_com_ap_pag_2 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_com_ap_pag_3 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_com_ap_pag_4 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_com_ap_pag_5 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_com_ap_pag_6 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_1 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_nao_vinculados_sem_ap_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(aproveitamento="Sem Aproveitamento")
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[:20]

        formandos_sem_ap_pag_2 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_3 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_4 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_5 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_6 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    if get_formacao != '' and get_formacao is not None:
        fme = FormacaoEmCurso.objects.get(id=get_formacao)
        fmc_pfa_id = fme.pfa_id
        pfac = PFACursos.objects.get(id=fmc_pfa_id)
        pfac_of_id = pfac.oferta_formativa_id
    else:
        pfac_of_id = 0

    total_horas_diurno_teoria = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_diurno_teoria'))['tempo_formacao_diurno_teoria__sum'] or 0
    total_horas_diurno_pratica = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_diurno_pratica'))['tempo_formacao_diurno_pratica__sum'] or 0
    total_horas_noturno_teorico = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_noturno_teoria'))['tempo_formacao_noturno_teoria__sum'] or 0
    total_horas_noturno_pratica = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_noturno_pratica'))['tempo_formacao_noturno_pratica__sum'] or 0
    total_horas_nao_presencial = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_nao_presencial'))['tempo_formacao_nao_presencial__sum'] or 0
    total_horas = total_horas_diurno_teoria + total_horas_diurno_pratica + total_horas_noturno_teorico + total_horas_noturno_pratica + total_horas_nao_presencial

    perfis = FormandosPerfil.objects.all()
    classificacoes = FormandosFormacaoEmCurso.objects.all()
    id_formacao_em_curso = int(get_formacao)

    context = {
        'final': final,
        'formandos': formandos,
        'formacao': formacao,
        'id_formacao_em_curso': id_formacao_em_curso,
        'data_convertida': data_convertida,
        'formandos_filter': formandos_filter,
        'feriados_anuais': feriados_anuais,
        'dec': dec,

        'perfis': perfis,
        'classificacoes': classificacoes,

        'nr_total_formandos_com_aproveitamento': nr_total_formandos_com_aproveitamento,
        'nr_total_formandos_sem_aproveitamento': nr_total_formandos_sem_aproveitamento,

        'nr_formandos_oficiais_exercito': nr_formandos_oficiais_exercito,
        'nr_formandos_sargentos_exercito': nr_formandos_sargentos_exercito,
        'nr_formandos_pracas_exercito': nr_formandos_pracas_exercito,
        'nr_formandos_oficiais_fa': nr_formandos_oficiais_fa,
        'nr_formandos_sargentos_fa': nr_formandos_sargentos_fa,
        'nr_formandos_pracas_fa': nr_formandos_pracas_fa,
        'nr_formandos_oficiais_mar': nr_formandos_oficiais_mar,
        'nr_formandos_sargentos_mar': nr_formandos_sargentos_mar,
        'nr_formandos_pracas_mar': nr_formandos_pracas_mar,
        'nr_formandos_gnr': nr_formandos_gnr,
        'nr_formandos_gf': nr_formandos_gf,
        'nr_formandos_psp': nr_formandos_psp,
        'nr_formandos_rc': nr_formandos_rc,
        'nr_formandos_civis': nr_formandos_civis,

        'nr_formandos_inf': nr_formandos_inf,
        'nr_formandos_art': nr_formandos_art,
        'nr_formandos_cav': nr_formandos_cav,
        'nr_formandos_eng': nr_formandos_eng,
        'nr_formandos_tm': nr_formandos_tm,
        'nr_formandos_admmil': nr_formandos_admmil,
        'nr_formandos_ssaude': nr_formandos_ssaude,
        'nr_formandos_smat': nr_formandos_smat,
        'nr_formandos_sge': nr_formandos_sge,
        'nr_formandos_bfanf': nr_formandos_bfanf,
        'nr_formandos_pq': nr_formandos_pq,
        'nr_formandos_pessec': nr_formandos_pessec,
        'nr_total_formandos': nr_total_formandos,

        'nr_total_formandos_aumentos': nr_total_formandos_aumentos,
        'nr_total_formandos_abates': nr_total_formandos_abates,
        'nr_formandos_soma': nr_formandos_soma,

        'total_horas': total_horas,
        'professores_oficiais': professores_oficiais,
        'instrutores': instrutores,
        'monitores': monitores,

        'qp': qp,
        'qpce': qpce,
        'rc': rc,

        'fonte_exercito': fonte_exercito,
        'fonte_forca_aerea': fonte_forca_aerea,
        'fonte_marinha': fonte_marinha,
        'fonte_gnr': fonte_gnr,
        'fonte_gf': fonte_gf,
        'fonte_psp': fonte_psp,

        'formandos_com_ap_pag_1': formandos_com_ap_pag_1,
        'formandos_nao_vinculados_com_ap_pag_1': formandos_nao_vinculados_com_ap_pag_1,
        'formandos_com_ap_pag_2': formandos_com_ap_pag_2,
        'formandos_com_ap_pag_3': formandos_com_ap_pag_3,
        'formandos_com_ap_pag_4': formandos_com_ap_pag_4,
        'formandos_com_ap_pag_5': formandos_com_ap_pag_5,
        'formandos_com_ap_pag_6': formandos_com_ap_pag_6,

        'formandos_sem_ap_pag_1': formandos_sem_ap_pag_1,
        'formandos_nao_vinculados_sem_ap_pag_1': formandos_nao_vinculados_sem_ap_pag_1,
        'formandos_sem_ap_pag_2': formandos_sem_ap_pag_2,
        'formandos_sem_ap_pag_3': formandos_sem_ap_pag_3,
        'formandos_sem_ap_pag_4': formandos_sem_ap_pag_4,
        'formandos_sem_ap_pag_5': formandos_sem_ap_pag_5,
        'formandos_sem_ap_pag_6': formandos_sem_ap_pag_6,

        'pag_com_ap_2': pag_com_ap_2,
        'pag_com_ap_3': pag_com_ap_3,
        'pag_com_ap_4': pag_com_ap_4,
        'pag_com_ap_5': pag_com_ap_5,
        'pag_com_ap_6': pag_com_ap_6,

        'pag_sem_ap_2': pag_sem_ap_2,
        'pag_sem_ap_3': pag_sem_ap_3,
        'pag_sem_ap_4': pag_sem_ap_4,
        'pag_sem_ap_5': pag_sem_ap_5,
        'pag_sem_ap_6': pag_sem_ap_6,

        'loop_linhas_extra_com_ap_pag_1': loop_linhas_extra_com_ap_pag_1,
        'loop_linhas_extra_com_ap_pag_2': loop_linhas_extra_com_ap_pag_2,
        'loop_linhas_extra_com_ap_pag_3': loop_linhas_extra_com_ap_pag_3,
        'loop_linhas_extra_com_ap_pag_4': loop_linhas_extra_com_ap_pag_4,
        'loop_linhas_extra_com_ap_pag_5': loop_linhas_extra_com_ap_pag_5,
        'loop_linhas_extra_com_ap_pag_6': loop_linhas_extra_com_ap_pag_6,

        'loop_linhas_extra_sem_ap_pag_1': loop_linhas_extra_sem_ap_pag_1,
        'loop_linhas_extra_sem_ap_pag_2': loop_linhas_extra_sem_ap_pag_2,
        'loop_linhas_extra_sem_ap_pag_3': loop_linhas_extra_sem_ap_pag_3,
        'loop_linhas_extra_sem_ap_pag_4': loop_linhas_extra_sem_ap_pag_4,
        'loop_linhas_extra_sem_ap_pag_5': loop_linhas_extra_sem_ap_pag_5,
        'loop_linhas_extra_sem_ap_pag_6': loop_linhas_extra_sem_ap_pag_6,
    }

    return render(request, 'gestao/em/secform/formandos/mapa_ci_1.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formacao_mapa_ci1_conjunto(request):
    final = 1
    conjunto = 1
    feriados_anuais = FeriadosGlobal.objects.all()
    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if get_formacao != '' and get_formacao is not None:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=get_formacao)).last()
    else:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=0)).last()

    if data != '' and data is not None:
        data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    if data_convertida.month == 12:
        dec = 1
    else:
        dec = 0

    formandos = PessoaVinculada.objects.filter(
        Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
        Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    formandos_filter = FormacaoEmCursoFilter(request.GET, queryset=formandos)

    if get_formacao != '' and get_formacao is not None:

        formandos_vinculados = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True)))

        formandos_nao_vinculados = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True)))

        nr_formandos_vinculados = formandos_vinculados.count()
        nr_formandos_nao_vinculados = formandos_nao_vinculados.count()

        nr_total_formandos = nr_formandos_vinculados + nr_formandos_nao_vinculados

        # CONTAGENS

        oficiais = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        instrutores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        monitores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        professores = FormacaoEmCursoFormadores.objects.filter(Q(formacao_em_curso=get_formacao) & Q(formador_externo_id__isnull=False)).annotate(Count('formador_externo_id', distinct=True)).count()
        professores_oficiais = professores + oficiais

        qp = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QP") & Q(formacao_em_curso=get_formacao)).count()
        qpce = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QPCE") & Q(formacao_em_curso=get_formacao)).count()
        rc = FormandosFormacaoEmCurso.objects.filter((Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC") | Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV")) & Q(formacao_em_curso=get_formacao)).count()

        fonte_exercito = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Exército") & Q(formacao_em_curso=get_formacao)).count()
        fonte_forca_aerea = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Força Aérea") & Q(formacao_em_curso=get_formacao)).count()
        fonte_marinha = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Marinha") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gnr = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GNR") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gf = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GF") & Q(formacao_em_curso=get_formacao)).count()
        fonte_psp = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="PSP") & Q(formacao_em_curso=get_formacao)).count()

        nr_formandos_oficiais_exercito = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__formando_perfil__ramo_fonte="Exército") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_oficiais_mar = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__formando_perfil__ramo_fonte="Marinha") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_oficiais_fa = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__formando_perfil__ramo_fonte="Força Aérea") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_sargentos_exercito = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__formando_perfil__ramo_fonte="Exército") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_sargentos_mar = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__formando_perfil__ramo_fonte="Marinha") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_sargentos_fa = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__formando_perfil__ramo_fonte="Força Aérea") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pracas_exercito = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__formando_perfil__ramo_fonte="Exército") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pracas_mar = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__formando_perfil__ramo_fonte="Marinha") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pracas_fa = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__formando_perfil__ramo_fonte="Força Aérea") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_gnr = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__ramo_fonte="GNR") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_gf = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__ramo_fonte="GF") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_psp = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__ramo_fonte="PSP") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_inf = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="INF") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_art = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="ART") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_cav = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="CAV") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_eng = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="ENG") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_tm = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="TM") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_admmil = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="ADM MIL") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_ssaude = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="S.SÁUDE") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_smat = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="S.MAT") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_sge = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="SGE") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_bfanf = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="BFANF") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pq = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="PQ") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pessec = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="PESSEC") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_rc = FormandosFormacaoEmCurso.objects.filter(
            (Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC") |
             Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV")) &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_vinculados_civis = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_nao_vinculados_civis = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_civis = nr_formandos_vinculados_civis + nr_formandos_nao_vinculados_civis

        nr_formandos_vinculados_aumentos = FormandosFormacaoEmCurso.objects.filter(
            Q(aumento_abate="Aumento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_nao_vinculados_aumentos = FormandosFormacaoEmCurso.objects.filter(
            Q(aumento_abate="Aumento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_total_formandos_aumentos = nr_formandos_vinculados_aumentos + nr_formandos_nao_vinculados_aumentos

        nr_formandos_vinculados_abates = FormandosFormacaoEmCurso.objects.filter(
            Q(aumento_abate="Abate") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_nao_vinculados_abates = FormandosFormacaoEmCurso.objects.filter(
            Q(aumento_abate="Abate") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_total_formandos_abates = nr_formandos_vinculados_abates + nr_formandos_nao_vinculados_abates

        nr_formandos_soma = nr_total_formandos + nr_total_formandos_aumentos - nr_total_formandos_abates

        nr_total_formandos_vinculados_com_aproveitamento = FormandosFormacaoEmCurso.objects.filter(
            Q(aproveitamento="Com Aproveitamento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            ~Q(aumento_abate="Abate")
        ).count()

        nr_total_formandos_nao_vinculados_com_aproveitamento = FormandosFormacaoEmCurso.objects.filter(
            Q(aproveitamento="Com Aproveitamento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            ~Q(aumento_abate="Abate")
        ).count()

        nr_total_formandos_com_aproveitamento = nr_total_formandos_vinculados_com_aproveitamento + nr_total_formandos_nao_vinculados_com_aproveitamento

        nr_total_formandos_vinculados_sem_aproveitamento = FormandosFormacaoEmCurso.objects.filter(
            Q(aproveitamento="Sem Aproveitamento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_total_formandos_nao_vinculados_sem_aproveitamento = FormandosFormacaoEmCurso.objects.filter(
            Q(aproveitamento="Sem Aproveitamento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_total_formandos_sem_aproveitamento = nr_total_formandos_vinculados_sem_aproveitamento + nr_total_formandos_nao_vinculados_sem_aproveitamento

        formandos_com_ap_pag_1 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[:20]

        formandos_nao_vinculados_com_ap_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso=get_formacao) &
            Q(aproveitamento="Com Aproveitamento")
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[:20]

        formandos_com_ap_pag_2 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[20:40]

        formandos_com_ap_pag_3 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[40:60]

        formandos_com_ap_pag_4 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[60:80]

        formandos_com_ap_pag_5 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[80:100]

        formandos_com_ap_pag_6 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[100:120]

        linhas_extra_com_ap_pag_1 = 20 - formandos_com_ap_pag_1.count() - formandos_nao_vinculados_com_ap_pag_1.count()
        loop_linhas_extra_com_ap_pag_1 = range(1, linhas_extra_com_ap_pag_1)
        linhas_extra_com_ap_pag_2 = 20 - formandos_com_ap_pag_2.count()
        loop_linhas_extra_com_ap_pag_2 = range(1, linhas_extra_com_ap_pag_2)
        linhas_extra_com_ap_pag_3 = 20 - formandos_com_ap_pag_3.count()
        loop_linhas_extra_com_ap_pag_3 = range(1, linhas_extra_com_ap_pag_3)
        linhas_extra_com_ap_pag_4 = 20 - formandos_com_ap_pag_4.count()
        loop_linhas_extra_com_ap_pag_4 = range(1, linhas_extra_com_ap_pag_4)
        linhas_extra_com_ap_pag_5 = 20 - formandos_com_ap_pag_5.count()
        loop_linhas_extra_com_ap_pag_5 = range(1, linhas_extra_com_ap_pag_5)
        linhas_extra_com_ap_pag_6 = 20 - formandos_com_ap_pag_6.count()
        loop_linhas_extra_com_ap_pag_6 = range(1, linhas_extra_com_ap_pag_6)

        formandos_sem_ap_pag_1 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[:20]

        formandos_nao_vinculados_sem_ap_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso=get_formacao) &
            Q(aproveitamento="Sem Aproveitamento")
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[:20]

        formandos_sem_ap_pag_2 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[20:40]

        formandos_sem_ap_pag_3 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[40:60]

        formandos_sem_ap_pag_4 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[60:80]

        formandos_sem_ap_pag_5 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[80:100]

        formandos_sem_ap_pag_6 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[100:120]

        linhas_extra_sem_ap_pag_1 = 20 - formandos_sem_ap_pag_1.count() - formandos_nao_vinculados_sem_ap_pag_1.count()
        loop_linhas_extra_sem_ap_pag_1 = range(1, linhas_extra_sem_ap_pag_1)
        linhas_extra_sem_ap_pag_2 = 20 - formandos_sem_ap_pag_2.count()
        loop_linhas_extra_sem_ap_pag_2 = range(1, linhas_extra_sem_ap_pag_2)
        linhas_extra_sem_ap_pag_3 = 20 - formandos_sem_ap_pag_3.count()
        loop_linhas_extra_sem_ap_pag_3 = range(1, linhas_extra_sem_ap_pag_3)
        linhas_extra_sem_ap_pag_4 = 20 - formandos_sem_ap_pag_4.count()
        loop_linhas_extra_sem_ap_pag_4 = range(1, linhas_extra_sem_ap_pag_4)
        linhas_extra_sem_ap_pag_5 = 20 - formandos_sem_ap_pag_5.count()
        loop_linhas_extra_sem_ap_pag_5 = range(1, linhas_extra_sem_ap_pag_5)
        linhas_extra_sem_ap_pag_6 = 20 - formandos_sem_ap_pag_6.count()
        loop_linhas_extra_sem_ap_pag_6 = range(1, linhas_extra_sem_ap_pag_6)

        if nr_total_formandos_com_aproveitamento > 20:
            pag_com_ap_2 = 1
        else:
            pag_com_ap_2 = 0

        if nr_total_formandos_com_aproveitamento > 40:
            pag_com_ap_3 = 1
        else:
            pag_com_ap_3 = 0

        if nr_total_formandos_com_aproveitamento > 60:
            pag_com_ap_4 = 1
        else:
            pag_com_ap_4 = 0

        if nr_total_formandos_com_aproveitamento > 80:
            pag_com_ap_5 = 1
        else:
            pag_com_ap_5 = 0

        if nr_total_formandos_com_aproveitamento > 100:
            pag_com_ap_6 = 1
        else:
            pag_com_ap_6 = 0

        if nr_total_formandos_sem_aproveitamento > 20:
            pag_sem_ap_2 = 1
        else:
            pag_sem_ap_2 = 0

        if nr_total_formandos_sem_aproveitamento > 40:
            pag_sem_ap_3 = 1
        else:
            pag_sem_ap_3 = 0

        if nr_total_formandos_sem_aproveitamento > 60:
            pag_sem_ap_4 = 1
        else:
            pag_sem_ap_4 = 0

        if nr_total_formandos_sem_aproveitamento > 80:
            pag_sem_ap_5 = 1
        else:
            pag_sem_ap_5 = 0

        if nr_total_formandos_sem_aproveitamento > 100:
            pag_sem_ap_6 = 1
        else:
            pag_sem_ap_6 = 0

        oficiais = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        instrutores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        monitores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        professores = FormacaoEmCursoFormadores.objects.filter(Q(formacao_em_curso=get_formacao) & Q(formador_externo_id__isnull=False)).annotate(Count('formador_externo_id', distinct=True)).count()
        professores_oficiais = professores + oficiais

        qp = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QP") & Q(formacao_em_curso=get_formacao)).count()
        qpce = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QPCE") & Q(formacao_em_curso=get_formacao)).count()
        rc = FormandosFormacaoEmCurso.objects.filter((Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC") | Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV")) & Q(formacao_em_curso=get_formacao)).count()

        fonte_exercito = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Exército") & Q(formacao_em_curso=get_formacao)).count()
        fonte_forca_aerea = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Força Aérea") & Q(formacao_em_curso=get_formacao)).count()
        fonte_marinha = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Marinha") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gnr = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GNR") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gf = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GF") & Q(formacao_em_curso=get_formacao)).count()
        fonte_psp = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="PSP") & Q(formacao_em_curso=get_formacao)).count()

    else:
        nr_total_formandos_com_aproveitamento = 0
        nr_total_formandos_sem_aproveitamento = 0

        nr_formandos_oficiais_exercito = 0
        nr_formandos_sargentos_exercito = 0
        nr_formandos_pracas_exercito = 0
        nr_formandos_oficiais_fa = 0
        nr_formandos_sargentos_fa = 0
        nr_formandos_pracas_fa = 0
        nr_formandos_oficiais_mar = 0
        nr_formandos_sargentos_mar = 0
        nr_formandos_pracas_mar = 0
        nr_formandos_gnr = 0
        nr_formandos_gf = 0
        nr_formandos_psp = 0

        nr_formandos_inf = 0
        nr_formandos_art = 0
        nr_formandos_cav = 0
        nr_formandos_eng = 0
        nr_formandos_tm = 0
        nr_formandos_admmil = 0
        nr_formandos_ssaude = 0
        nr_formandos_smat = 0
        nr_formandos_sge = 0
        nr_formandos_bfanf = 0
        nr_formandos_pq = 0
        nr_formandos_pessec = 0

        nr_formandos_rc = 0
        nr_formandos_civis = 0
        nr_total_formandos = 0
        professores_oficiais = 0
        instrutores = 0
        monitores = 0

        qp = 0
        qpce = 0
        rc = 0

        fonte_exercito = 0
        fonte_forca_aerea = 0
        fonte_marinha = 0
        fonte_gnr = 0
        fonte_gf = 0
        fonte_psp = 0

        nr_total_formandos_aumentos = 0
        nr_total_formandos_abates = 0
        nr_formandos_soma = 0

        pag_com_ap_2 = 0
        pag_com_ap_3 = 0
        pag_com_ap_4 = 0
        pag_com_ap_5 = 0
        pag_com_ap_6 = 0

        pag_sem_ap_2 = 0
        pag_sem_ap_3 = 0
        pag_sem_ap_4 = 0
        pag_sem_ap_5 = 0
        pag_sem_ap_6 = 0

        loop_linhas_extra_com_ap_pag_1 = 0
        loop_linhas_extra_com_ap_pag_2 = 0
        loop_linhas_extra_com_ap_pag_3 = 0
        loop_linhas_extra_com_ap_pag_4 = 0
        loop_linhas_extra_com_ap_pag_5 = 0
        loop_linhas_extra_com_ap_pag_6 = 0

        loop_linhas_extra_sem_ap_pag_1 = 0
        loop_linhas_extra_sem_ap_pag_2 = 0
        loop_linhas_extra_sem_ap_pag_3 = 0
        loop_linhas_extra_sem_ap_pag_4 = 0
        loop_linhas_extra_sem_ap_pag_5 = 0
        loop_linhas_extra_sem_ap_pag_6 = 0

        formandos_com_ap_pag_1 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_nao_vinculados_com_ap_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(aproveitamento="Com Aproveitamento")
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')

        formandos_com_ap_pag_2 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_com_ap_pag_3 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_com_ap_pag_4 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_com_ap_pag_5 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_com_ap_pag_6 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_1 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_nao_vinculados_sem_ap_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(aproveitamento="Sem Aproveitamento")
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[:20]

        formandos_sem_ap_pag_2 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_3 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_4 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_5 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_6 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    if get_formacao != '' and get_formacao is not None:
        fme = FormacaoEmCurso.objects.get(id=get_formacao)
        fmc_pfa_id = fme.pfa_id
        pfac = PFACursos.objects.get(id=fmc_pfa_id)
        pfac_of_id = pfac.oferta_formativa_id
    else:
        pfac_of_id = 0

    total_horas_diurno_teoria = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_diurno_teoria'))['tempo_formacao_diurno_teoria__sum'] or 0
    total_horas_diurno_pratica = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_diurno_pratica'))['tempo_formacao_diurno_pratica__sum'] or 0
    total_horas_noturno_teorico = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_noturno_teoria'))['tempo_formacao_noturno_teoria__sum'] or 0
    total_horas_noturno_pratica = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_noturno_pratica'))['tempo_formacao_noturno_pratica__sum'] or 0
    total_horas_nao_presencial = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_nao_presencial'))['tempo_formacao_nao_presencial__sum'] or 0
    total_horas = total_horas_diurno_teoria + total_horas_diurno_pratica + total_horas_noturno_teorico + total_horas_noturno_pratica + total_horas_nao_presencial

    perfis = FormandosPerfil.objects.all()
    classificacoes = FormandosFormacaoEmCurso.objects.all()
    id_formacao_em_curso = int(get_formacao)

    context = {
        'final': final,
        'conjunto': conjunto,
        'formandos': formandos,
        'formacao': formacao,
        'id_formacao_em_curso': id_formacao_em_curso,
        'data_convertida': data_convertida,
        'formandos_filter': formandos_filter,
        'feriados_anuais': feriados_anuais,
        'dec': dec,

        'perfis': perfis,
        'classificacoes': classificacoes,

        'nr_total_formandos_com_aproveitamento': nr_total_formandos_com_aproveitamento,
        'nr_total_formandos_sem_aproveitamento': nr_total_formandos_sem_aproveitamento,

        'nr_formandos_oficiais_exercito': nr_formandos_oficiais_exercito,
        'nr_formandos_sargentos_exercito': nr_formandos_sargentos_exercito,
        'nr_formandos_pracas_exercito': nr_formandos_pracas_exercito,
        'nr_formandos_oficiais_fa': nr_formandos_oficiais_fa,
        'nr_formandos_sargentos_fa': nr_formandos_sargentos_fa,
        'nr_formandos_pracas_fa': nr_formandos_pracas_fa,
        'nr_formandos_oficiais_mar': nr_formandos_oficiais_mar,
        'nr_formandos_sargentos_mar': nr_formandos_sargentos_mar,
        'nr_formandos_pracas_mar': nr_formandos_pracas_mar,
        'nr_formandos_gnr': nr_formandos_gnr,
        'nr_formandos_gf': nr_formandos_gf,
        'nr_formandos_psp': nr_formandos_psp,
        'nr_formandos_rc': nr_formandos_rc,
        'nr_formandos_civis': nr_formandos_civis,

        'nr_formandos_inf': nr_formandos_inf,
        'nr_formandos_art': nr_formandos_art,
        'nr_formandos_cav': nr_formandos_cav,
        'nr_formandos_eng': nr_formandos_eng,
        'nr_formandos_tm': nr_formandos_tm,
        'nr_formandos_admmil': nr_formandos_admmil,
        'nr_formandos_ssaude': nr_formandos_ssaude,
        'nr_formandos_smat': nr_formandos_smat,
        'nr_formandos_sge': nr_formandos_sge,
        'nr_formandos_bfanf': nr_formandos_bfanf,
        'nr_formandos_pq': nr_formandos_pq,
        'nr_formandos_pessec': nr_formandos_pessec,
        'nr_total_formandos': nr_total_formandos,

        'nr_total_formandos_aumentos': nr_total_formandos_aumentos,
        'nr_total_formandos_abates': nr_total_formandos_abates,
        'nr_formandos_soma': nr_formandos_soma,

        'total_horas': total_horas,
        'professores_oficiais': professores_oficiais,
        'instrutores': instrutores,
        'monitores': monitores,

        'qp': qp,
        'qpce': qpce,
        'rc': rc,

        'fonte_exercito': fonte_exercito,
        'fonte_forca_aerea': fonte_forca_aerea,
        'fonte_marinha': fonte_marinha,
        'fonte_gnr': fonte_gnr,
        'fonte_gf': fonte_gf,
        'fonte_psp': fonte_psp,

        'formandos_com_ap_pag_1': formandos_com_ap_pag_1,
        'formandos_nao_vinculados_com_ap_pag_1': formandos_nao_vinculados_com_ap_pag_1,
        'formandos_com_ap_pag_2': formandos_com_ap_pag_2,
        'formandos_com_ap_pag_3': formandos_com_ap_pag_3,
        'formandos_com_ap_pag_4': formandos_com_ap_pag_4,
        'formandos_com_ap_pag_5': formandos_com_ap_pag_5,
        'formandos_com_ap_pag_6': formandos_com_ap_pag_6,

        'formandos_sem_ap_pag_1': formandos_sem_ap_pag_1,
        'formandos_nao_vinculados_sem_ap_pag_1': formandos_nao_vinculados_sem_ap_pag_1,
        'formandos_sem_ap_pag_2': formandos_sem_ap_pag_2,
        'formandos_sem_ap_pag_3': formandos_sem_ap_pag_3,
        'formandos_sem_ap_pag_4': formandos_sem_ap_pag_4,
        'formandos_sem_ap_pag_5': formandos_sem_ap_pag_5,
        'formandos_sem_ap_pag_6': formandos_sem_ap_pag_6,

        'pag_com_ap_2': pag_com_ap_2,
        'pag_com_ap_3': pag_com_ap_3,
        'pag_com_ap_4': pag_com_ap_4,
        'pag_com_ap_5': pag_com_ap_5,
        'pag_com_ap_6': pag_com_ap_6,

        'pag_sem_ap_2': pag_sem_ap_2,
        'pag_sem_ap_3': pag_sem_ap_3,
        'pag_sem_ap_4': pag_sem_ap_4,
        'pag_sem_ap_5': pag_sem_ap_5,
        'pag_sem_ap_6': pag_sem_ap_6,

        'loop_linhas_extra_com_ap_pag_1': loop_linhas_extra_com_ap_pag_1,
        'loop_linhas_extra_com_ap_pag_2': loop_linhas_extra_com_ap_pag_2,
        'loop_linhas_extra_com_ap_pag_3': loop_linhas_extra_com_ap_pag_3,
        'loop_linhas_extra_com_ap_pag_4': loop_linhas_extra_com_ap_pag_4,
        'loop_linhas_extra_com_ap_pag_5': loop_linhas_extra_com_ap_pag_5,
        'loop_linhas_extra_com_ap_pag_6': loop_linhas_extra_com_ap_pag_6,

        'loop_linhas_extra_sem_ap_pag_1': loop_linhas_extra_sem_ap_pag_1,
        'loop_linhas_extra_sem_ap_pag_2': loop_linhas_extra_sem_ap_pag_2,
        'loop_linhas_extra_sem_ap_pag_3': loop_linhas_extra_sem_ap_pag_3,
        'loop_linhas_extra_sem_ap_pag_4': loop_linhas_extra_sem_ap_pag_4,
        'loop_linhas_extra_sem_ap_pag_5': loop_linhas_extra_sem_ap_pag_5,
        'loop_linhas_extra_sem_ap_pag_6': loop_linhas_extra_sem_ap_pag_6,
    }

    return render(request, 'gestao/em/secform/formandos/mapa_ci_1.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_guias_marcha(request, pk=None):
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

    return render(request, 'gestao/em/secform/formandos/guias_marcha.html', context)


# FORMANDOS - FORMANDO


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_perfil(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    formacoes = FormandosFormacaoEmCurso.objects.filter(user=pk).order_by('formacao_em_curso__pfa__data_inicio')
    formando = get_object_or_404(PessoaVinculada, user=pk)
    form = FormandosFormacaoEmCursoForm(request.POST or None, request.FILES or None, initial={'user': pk})
    perfil_get = FormandosPerfil.objects.filter(user_id=pk)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formandos_formando_perfil", kwargs={'pk': pk}))

    perfil = FormandosPerfil.objects.filter(user_id=pk)
    check_perfil = perfil.count()

    context = {
        'feriados_anuais': feriados_anuais,
        'formando': formando,
        'perfil': perfil,
        'perfil_get': perfil_get,
        'formacoes': formacoes,
        'form': form,
        'check_perfil': check_perfil,
    }

    return render(request, 'gestao/em/secform/formandos/formando/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_perfil_formacao_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    editar = 1
    formacoes = FormandosFormacaoEmCurso.objects.filter(user=pk).order_by('formacao_em_curso__pfa__data_inicio')
    formando = get_object_or_404(PessoaVinculada, user=pk)
    formacao = get_object_or_404(FormandosFormacaoEmCurso, user=pk, id=pkk)
    form = FormandosFormacaoEmCursoForm(request.POST or None, request.FILES or None, instance=formacao)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Formação editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formandos_formando_perfil", kwargs={'pk': pk}))

    perfil = FormandosPerfil.objects.filter(user_id=pk)
    check_perfil = perfil.count()

    context = {
        'feriados_anuais': feriados_anuais,
        'formando': formando,
        'formacao': formacao,
        'formacoes': formacoes,
        'form': form,
        'perfil': perfil,
        'check_perfil': check_perfil,
        'editar': editar,
    }

    return render(request, 'gestao/em/secform/formandos/formando/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_perfil_adicionar(request, pk=None):
    formacoes = FormandosFormacaoEmCurso.objects.filter(user=pk).order_by('formacao_em_curso__pfa__data_inicio')
    formando = get_object_or_404(PessoaVinculada, user=pk)
    form = FormandosPerfilForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formandos_formando_perfil", kwargs={'pk': pk}))

    context = {
        'formando': formando,
        'form': form,
        'formacoes': formacoes,
    }

    return render(request, 'gestao/em/secform/formandos/formando/perfil.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_perfil_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    formacoes = FormandosFormacaoEmCurso.objects.filter(user=pk).order_by('formacao_em_curso__pfa__data_inicio')
    formando = get_object_or_404(PessoaVinculada, user=pk)
    perfil = get_object_or_404(FormandosPerfil, user_id=pk, id=pkk)
    perfil_get = FormandosPerfil.objects.get(user_id=pk)
    form = FormandosPerfilForm(request.POST or None, request.FILES or None, instance=perfil)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Editado com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formandos_formando_perfil", kwargs={'pk': pk}))

    context = {
        'formando': formando,
        'formacoes': formacoes,
        'form': form,
        'feriados_anuais': feriados_anuais,
        'perfil_get': perfil_get,
    }

    return render(request, 'gestao/em/secform/formandos/formando/perfil.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_perfil_formacao_apagar(request, pk=None, pkk=None):
    formando = get_object_or_404(PessoaVinculada, user=pk)
    formacao = get_object_or_404(FormandosFormacaoEmCurso, id=pkk).delete()

    context = {
        'formando': formando,
        'formacao': formacao,
    }

    return HttpResponseRedirect(reverse("em_secform_formandos_formando_perfil", kwargs={'pk': pk}))


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_requisicao(request, pk=None):
    formando = get_object_or_404(PessoaVinculada, user=pk)
    perfil = get_object_or_404(FormandosPerfil, user=pk)
    formacoes = FormandosFormacaoEmCurso.objects.filter(user=pk).order_by('-id')[0]

    context = {
        'formando': formando,
        'perfil': perfil,
        'formacoes': formacoes,
    }

    return render(request, 'gestao/em/secform/formandos/formando/requisicao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_nao_vinculado_requisicao(request, pk=None):
    formando_nao_vinculado = 1
    formando = get_object_or_404(PessoaNaoVinculada, id=pk)
    perfil = get_object_or_404(FormandosPerfil, user_nao_vinculado=pk)
    formacoes = FormandosFormacaoEmCurso.objects.filter(user_nao_vinculado=pk).order_by('-id')[0]

    context = {
        'formando': formando,
        'formando_nao_vinculado': formando_nao_vinculado,
        'perfil': perfil,
        'formacoes': formacoes,
    }

    return render(request, 'gestao/em/secform/formandos/formando/requisicao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_diploma_certificado(request, pk=None, pkk=None, pkkk=None):
    formando = get_object_or_404(PessoaVinculada, user=pk)
    diploma_certificado = get_object_or_404(FormandosFormacaoEmCurso, user=pk, formacao_em_curso=pkk)
    entidade_que_assina = get_object_or_404(EntidadeAssinaCertificados, id=1)

    oferta = get_object_or_404(OfertaFormativa, id=pkkk)
    modulos = Modulos.objects.all().order_by('codigo')

    total_diurno_teoria = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_diurno_teoria'))['tempo_formacao_diurno_teoria__sum'] or 0
    total_diurno_pratica = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_diurno_pratica'))['tempo_formacao_diurno_pratica__sum'] or 0
    total_noturno_teorico = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_noturno_teoria'))['tempo_formacao_noturno_teoria__sum'] or 0
    total_noturno_pratica = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_noturno_pratica'))['tempo_formacao_noturno_pratica__sum'] or 0
    total_nao_presencial = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_nao_presencial'))['tempo_formacao_nao_presencial__sum'] or 0
    total = total_diurno_teoria + total_diurno_pratica + total_noturno_teorico + total_noturno_pratica + total_nao_presencial

    perfil_formando = get_object_or_404(FormandosPerfil, user=pk)

    context = {
        'formando': formando,
        'perfil_formando': perfil_formando,
        'diploma_certificado': diploma_certificado,
        'entidade_que_assina': entidade_que_assina,

        "oferta": oferta,
        "modulos": modulos,
        "total_diurno_teoria": total_diurno_teoria,
        "total_diurno_pratica": total_diurno_pratica,
        "total_noturno_teorico": total_noturno_teorico,
        "total_noturno_pratica": total_noturno_pratica,
        "total_nao_presencial": total_nao_presencial,
        "total": total,
    }

    return render(request, 'gestao/em/secform/formandos/formando/diploma_certificado.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_diploma_certificado_melhor_classificado_geral(request, pk=None, pkk=None, pkkk=None):
    formando = get_object_or_404(PessoaVinculada, user=pk)
    formando_em_curso = get_object_or_404(FormandosFormacaoEmCurso, user=pk)
    diploma_certificado = get_object_or_404(FormandosFormacaoEmCurso, user=pk, formacao_em_curso=pkk)
    entidade_que_assina = get_object_or_404(EntidadeAssinaCertificados, id=1)

    oferta = get_object_or_404(OfertaFormativa, id=pkkk)
    modulos = Modulos.objects.all()

    total_diurno_teoria = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_diurno_teoria'))['tempo_formacao_diurno_teoria__sum'] or 0
    total_diurno_pratica = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_diurno_pratica'))['tempo_formacao_diurno_pratica__sum'] or 0
    total_noturno_teorico = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_noturno_teoria'))['tempo_formacao_noturno_teoria__sum'] or 0
    total_noturno_pratica = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_noturno_pratica'))['tempo_formacao_noturno_pratica__sum'] or 0
    total_nao_presencial = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_nao_presencial'))['tempo_formacao_nao_presencial__sum'] or 0
    total = total_diurno_teoria + total_diurno_pratica + total_noturno_teorico + total_noturno_pratica + total_nao_presencial

    perfil_formando = get_object_or_404(FormandosPerfil, user=pk)

    context = {
        'formando': formando,
        'perfil_formando': perfil_formando,
        'formando_em_curso': formando_em_curso,
        'diploma_certificado': diploma_certificado,
        'entidade_que_assina': entidade_que_assina,

        "oferta": oferta,
        "modulos": modulos,
        "total_diurno_teoria": total_diurno_teoria,
        "total_diurno_pratica": total_diurno_pratica,
        "total_noturno_teorico": total_noturno_teorico,
        "total_noturno_pratica": total_noturno_pratica,
        "total_nao_presencial": total_nao_presencial,
        "total": total,
    }

    return render(request, 'gestao/em/secform/formandos/formando/diploma_certificado_melhor_classificado_geral.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_diploma_certificado_melhor_classificado_complementar(request, pk=None, pkk=None, pkkk=None):
    complementar = 1
    formando = get_object_or_404(PessoaVinculada, user=pk)
    formando_em_curso = get_object_or_404(FormandosFormacaoEmCurso, user=pk)
    diploma_certificado = get_object_or_404(FormandosFormacaoEmCurso, user=pk, formacao_em_curso=pkk)
    entidade_que_assina = get_object_or_404(EntidadeAssinaCertificados, id=1)

    oferta = get_object_or_404(OfertaFormativa, id=pkkk)
    modulos = Modulos.objects.all()

    total_diurno_teoria = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_diurno_teoria'))['tempo_formacao_diurno_teoria__sum'] or 0
    total_diurno_pratica = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_diurno_pratica'))['tempo_formacao_diurno_pratica__sum'] or 0
    total_noturno_teorico = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_noturno_teoria'))['tempo_formacao_noturno_teoria__sum'] or 0
    total_noturno_pratica = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_noturno_pratica'))['tempo_formacao_noturno_pratica__sum'] or 0
    total_nao_presencial = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_nao_presencial'))['tempo_formacao_nao_presencial__sum'] or 0
    total = total_diurno_teoria + total_diurno_pratica + total_noturno_teorico + total_noturno_pratica + total_nao_presencial

    context = {
        'complementar': complementar,
        'formando': formando,
        'formando_em_curso': formando_em_curso,
        'diploma_certificado': diploma_certificado,
        'entidade_que_assina': entidade_que_assina,

        "oferta": oferta,
        "modulos": modulos,
        "total_diurno_teoria": total_diurno_teoria,
        "total_diurno_pratica": total_diurno_pratica,
        "total_noturno_teorico": total_noturno_teorico,
        "total_noturno_pratica": total_noturno_pratica,
        "total_nao_presencial": total_nao_presencial,
        "total": total,
    }

    return render(request, 'gestao/em/secform/formandos/formando/diploma_certificado_melhor_classificado_ib_ic.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_diploma_certificado_melhor_classificado_basica(request, pk=None, pkk=None, pkkk=None):
    formando = get_object_or_404(PessoaVinculada, user=pk)
    diploma_certificado = get_object_or_404(FormandosFormacaoEmCurso, user=pk, formacao_em_curso=pkk)
    formando_em_curso = get_object_or_404(FormandosFormacaoEmCurso, user=pk)
    nome_cmdt = get_object_or_404(NomeEntidadeGuiasMarcha, id=1)
    posto_cmdt = "Cor Tm (Engº)"

    oferta = get_object_or_404(OfertaFormativa, id=pkkk)
    modulos = Modulos.objects.all()

    total_diurno_teoria = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_diurno_teoria'))['tempo_formacao_diurno_teoria__sum'] or 0
    total_diurno_pratica = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_diurno_pratica'))['tempo_formacao_diurno_pratica__sum'] or 0
    total_noturno_teorico = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_noturno_teoria'))['tempo_formacao_noturno_teoria__sum'] or 0
    total_noturno_pratica = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_noturno_pratica'))['tempo_formacao_noturno_pratica__sum'] or 0
    total_nao_presencial = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_nao_presencial'))['tempo_formacao_nao_presencial__sum'] or 0
    total = total_diurno_teoria + total_diurno_pratica + total_noturno_teorico + total_noturno_pratica + total_nao_presencial

    context = {
        'formando': formando,
        'diploma_certificado': diploma_certificado,
        'nome_cmdt': nome_cmdt,
        'posto_cmdt': posto_cmdt,
        'formando_em_curso': formando_em_curso,

        "oferta": oferta,
        "modulos": modulos,
        "total_diurno_teoria": total_diurno_teoria,
        "total_diurno_pratica": total_diurno_pratica,
        "total_noturno_teorico": total_noturno_teorico,
        "total_noturno_pratica": total_noturno_pratica,
        "total_nao_presencial": total_nao_presencial,
        "total": total,
    }

    return render(request, 'gestao/em/secform/formandos/formando/diploma_certificado_melhor_classificado_ib_ic.html', context)


# FORMANDOS - FORMANDO NÃO VINCULADO

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_nao_vinculado_perfil(request, pk=None):
    formando_nao_vinculado = 1
    formacoes = FormandosFormacaoEmCurso.objects.filter(user_nao_vinculado=pk).order_by('formacao_em_curso__pfa__data_inicio')
    formando = get_object_or_404(PessoaNaoVinculada, id=pk)
    form = FormandosFormacaoEmCursoForm(request.POST or None, request.FILES or None, initial={'user_nao_vinculado': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formandos_formando_nao_vinculado_perfil", kwargs={'pk': pk}))

    perfil = FormandosPerfil.objects.filter(user_nao_vinculado_id=pk)
    check_perfil = perfil.count()

    context = {
        'formando': formando,
        'formando_nao_vinculado': formando_nao_vinculado,
        'formacoes': formacoes,
        'form': form,
        'perfil': perfil,
        'check_perfil': check_perfil,
    }

    return render(request, 'gestao/em/secform/formandos/formando/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_nao_vinculado_perfil_formacao_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    formando_nao_vinculado = 1
    editar = 1

    formacoes = FormandosFormacaoEmCurso.objects.filter(user_nao_vinculado=pk).order_by('formacao_em_curso__pfa__data_inicio')
    formando = get_object_or_404(PessoaNaoVinculada, id=pk)
    formacao = get_object_or_404(FormandosFormacaoEmCurso, user_nao_vinculado=pk, id=pkk)

    form = FormandosFormacaoEmCursoForm(request.POST or None, request.FILES or None, instance=formacao)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Formação editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formandos_formando_nao_vinculado_perfil", kwargs={'pk': pk}))

    perfil = FormandosPerfil.objects.filter(user_nao_vinculado_id=pk)
    check_perfil = perfil.count()

    context = {
        'feriados_anuais': feriados_anuais,
        'formando': formando,
        'formando_nao_vinculado': formando_nao_vinculado,
        'formacao': formacao,
        'formacoes': formacoes,
        'form': form,
        'perfil': perfil,
        'check_perfil': check_perfil,
        'editar': editar,
    }

    return render(request, 'gestao/em/secform/formandos/formando/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_nao_vinculado_perfil_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    formando_nao_vinculado = 1

    formacoes = FormandosFormacaoEmCurso.objects.filter(user_nao_vinculado=pk).order_by('formacao_em_curso__pfa__data_inicio')
    formando = get_object_or_404(PessoaNaoVinculada, id=pk)
    form = FormandosPerfilForm(request.POST or None, request.FILES or None, initial={'user_nao_vinculado': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formandos_formando_nao_vinculado_perfil", kwargs={'pk': pk}))

    context = {
        'feriados_anuais': feriados_anuais,
        'formando': formando,
        'formando_nao_vinculado': formando_nao_vinculado,
        'form': form,
        'formacoes': formacoes,
    }

    return render(request, 'gestao/em/secform/formandos/formando/perfil.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_nao_vinculado_perfil_editar(request, pk=None, pkk=None):
    formando_nao_vinculado = 1
    feriados_anuais = FeriadosGlobal.objects.all()

    formacoes = FormandosFormacaoEmCurso.objects.filter(user_nao_vinculado=pk).order_by('formacao_em_curso__pfa__data_inicio')
    formando = get_object_or_404(PessoaNaoVinculada, id=pk)

    perfil = get_object_or_404(FormandosPerfil, user_nao_vinculado=pk, id=pkk)

    form = FormandosPerfilForm(request.POST or None, request.FILES or None, instance=perfil)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Editado com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formandos_formando_nao_vinculado_perfil", kwargs={'pk': pk}))

    context = {
        'formando': formando,
        'formando_nao_vinculado': formando_nao_vinculado,
        'formacoes': formacoes,
        'form': form,
        'feriados_anuais': feriados_anuais,
    }

    return render(request, 'gestao/em/secform/formandos/formando/perfil.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_nao_vinculado_perfil_formacao_apagar(request, pk=None, pkk=None):
    formando_nao_vinculado = 1
    formando = get_object_or_404(PessoaNaoVinculada, id=pk)
    formacao = get_object_or_404(FormandosFormacaoEmCurso, id=pkk).delete()

    context = {
        'formando': formando,
        'formando_nao_vinculado': formando_nao_vinculado,
        'formacao': formacao,
    }

    return HttpResponseRedirect(reverse("em_secform_formandos_formando_nao_vinculado_perfil", kwargs={'pk': pk}))


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_nao_vinculado_diploma_certificado(request, pk=None, pkk=None, pkkk=None):
    formando_nao_vinculado = 1

    formando = get_object_or_404(PessoaNaoVinculada, id=pk)
    diploma_certificado = get_object_or_404(FormandosFormacaoEmCurso, user_nao_vinculado=pk, formacao_em_curso=pkk)
    entidade_que_assina = get_object_or_404(EntidadeAssinaCertificados, id=1)

    oferta = get_object_or_404(OfertaFormativa, id=pkkk)
    modulos = Modulos.objects.all()

    total_diurno_teoria = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_diurno_teoria'))['tempo_formacao_diurno_teoria__sum'] or 0
    total_diurno_pratica = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_diurno_pratica'))['tempo_formacao_diurno_pratica__sum'] or 0
    total_noturno_teorico = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_noturno_teoria'))['tempo_formacao_noturno_teoria__sum'] or 0
    total_noturno_pratica = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_noturno_pratica'))['tempo_formacao_noturno_pratica__sum'] or 0
    total_nao_presencial = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_nao_presencial'))['tempo_formacao_nao_presencial__sum'] or 0
    total = total_diurno_teoria + total_diurno_pratica + total_noturno_teorico + total_noturno_pratica + total_nao_presencial

    context = {
        'formando': formando,
        'formando_nao_vinculado': formando_nao_vinculado,
        'diploma_certificado': diploma_certificado,
        'entidade_que_assina': entidade_que_assina,

        "oferta": oferta,
        "modulos": modulos,
        "total_diurno_teoria": total_diurno_teoria,
        "total_diurno_pratica": total_diurno_pratica,
        "total_noturno_teorico": total_noturno_teorico,
        "total_noturno_pratica": total_noturno_pratica,
        "total_nao_presencial": total_nao_presencial,
        "total": total,
    }

    return render(request, 'gestao/em/secform/formandos/formando/diploma_certificado.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formando_nao_vinculado_diploma_certificado_melhor_classificado(request, pk=None, pkk=None, pkkk=None):
    formando_nao_vinculado = 1

    formando = get_object_or_404(PessoaNaoVinculada, id=pk)
    diploma_certificado = get_object_or_404(FormandosFormacaoEmCurso, user_nao_vinculado=pk, formacao_em_curso=pkk)
    nome_cmdt = get_object_or_404(NomeEntidadeGuiasMarcha, id=1)
    posto_cmdt = "Cor Tm (Engº)"

    oferta = get_object_or_404(OfertaFormativa, id=pkkk)
    modulos = Modulos.objects.all()

    total_diurno_teoria = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_diurno_teoria'))['tempo_formacao_diurno_teoria__sum'] or 0
    total_diurno_pratica = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_diurno_pratica'))['tempo_formacao_diurno_pratica__sum'] or 0
    total_noturno_teorico = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_noturno_teoria'))['tempo_formacao_noturno_teoria__sum'] or 0
    total_noturno_pratica = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_noturno_pratica'))['tempo_formacao_noturno_pratica__sum'] or 0
    total_nao_presencial = Modulos.objects.filter(oferta_formativa_id=pkkk).aggregate(Sum('tempo_formacao_nao_presencial'))['tempo_formacao_nao_presencial__sum'] or 0
    total = total_diurno_teoria + total_diurno_pratica + total_noturno_teorico + total_noturno_pratica + total_nao_presencial

    context = {
        'formando': formando,
        'formando_nao_vinculado': formando_nao_vinculado,
        'diploma_certificado': diploma_certificado,
        'nome_cmdt': nome_cmdt,
        'posto_cmdt': posto_cmdt,

        "oferta": oferta,
        "modulos": modulos,
        "total_diurno_teoria": total_diurno_teoria,
        "total_diurno_pratica": total_diurno_pratica,
        "total_noturno_teorico": total_noturno_teorico,
        "total_noturno_pratica": total_noturno_pratica,
        "total_nao_presencial": total_nao_presencial,
        "total": total,
    }

    return render(request, 'gestao/em/secform/formandos/formando/diploma_certificado_melhor_classificado.html', context)


# FORMADORES

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formadores(request):
    context = {}
    return render(request, 'gestao/em/secform/formadores/index.html', context)


# FORMADORES - BOLSA DE FORMADORES

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formadores_bolsa_formadores(request):
    formadores_internos = FormadoresInternos.objects.all().order_by('formador__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    formadores_externos = FormadoresExternos.objects.all()
    context = {
        "formadores_internos": formadores_internos,
        "formadores_externos": formadores_externos
    }
    return render(request, 'gestao/em/secform/formadores/bolsa_formadores/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formadores_bolsa_formadores_internos_adicionar(request):
    adicionar = 1
    form = FormadoresInternosForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        form.save_m2m()
        messages.success(request, 'Formador Interno adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formadores_bolsa_formadores"))

    context = {
        "adicionar": adicionar,
        "form": form,
    }

    return render(request, 'gestao/em/secform/formadores/bolsa_formadores/interno.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formadores_bolsa_formadores_internos_editar(request, pk=None):
    editar = 1
    formador = get_object_or_404(FormadoresInternos, id=pk)
    form = FormadoresInternosForm(request.POST or None, request.FILES or None, instance=formador)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        form.save_m2m()
        messages.success(request, 'Formador Interno editado com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formadores_bolsa_formadores"))

    context = {
        "editar": editar,
        "form": form,
    }

    return render(request, 'gestao/em/secform/formadores/bolsa_formadores/interno.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formadores_bolsa_formadores_internos_apagar(request, pk=None):
    formador_interno = get_object_or_404(FormadoresInternos, id=pk).delete()
    context = {
        'formador_interno': formador_interno,
    }
    return HttpResponseRedirect(reverse("em_secform_formadores_bolsa_formadores"))


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formadores_bolsa_formadores_externos_adicionar(request):
    adicionar = 1
    form = FormadoresExternosForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        form.save_m2m()
        messages.success(request, 'Formador Externo adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formadores_bolsa_formadores"))

    context = {
        "adicionar": adicionar,
        "form": form,
    }

    return render(request, 'gestao/em/secform/formadores/bolsa_formadores/externo.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formadores_bolsa_formadores_externos_editar(request, pk=None):
    editar = 1
    formador = get_object_or_404(FormadoresExternos, id=pk)
    form = FormadoresExternosForm(request.POST or None, request.FILES or None, instance=formador)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        form.save_m2m()
        messages.success(request, 'Formador Externo editado com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formadores_bolsa_formadores"))

    context = {
        "editar": editar,
        "form": form,
    }

    return render(request, 'gestao/em/secform/formadores/bolsa_formadores/externo.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formadores_bolsa_formadores_externos_apagar(request, pk=None):
    apagar = 1
    formador_externo = get_object_or_404(FormadoresExternos, id=pk)
    if request.method == 'POST':
        formador_externo.delete()
        messages.success(request, 'Formador Externo apagado com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secform_formadores_bolsa_formadores"))

    context = {
        "apagar": apagar,
        "formador_externo": formador_externo,
    }

    return render(request, 'gestao/em/secform/formadores/bolsa_formadores/externo.html', context)


# FORMADORES - GABINETES

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formadores_gabinetes(request):
    context = {}
    return render(request, 'gestao/em/secform/formadores/gabinetes/index.html', context)


# CERTIFICAÇÕES

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formadores_certificacoes(request):
    formadores_internos = FormadoresInternos.objects.all().order_by('formador__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    formadores_externos = FormadoresExternos.objects.all()

    context = {
        "formadores_internos": formadores_internos,
        "formadores_externos": formadores_externos
    }
    return render(request, 'gestao/em/secform/formadores/certificacoes/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formadores_certificacoes_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    carreira_certificacoes = PessoaVinculadaCarreiraCertificacoes.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    form = PessoaVinculadaCarreiraCertificacoesForm(request.POST or None, request.FILES or None, initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Certificação adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formadores_certificacoes"))

    context = {
        "user": user,
        'pessoa_vinculada': pessoa_vinculada,
        "form": form,
        "carreira_certificacoes": carreira_certificacoes,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/em/secform/formadores/certificacoes/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formadores_certificacoes_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    carreira_certificacoes = PessoaVinculadaCarreiraCertificacoes.objects.all()
    user = get_object_or_404(User, id=pk)
    certificacao = get_object_or_404(PessoaVinculadaCarreiraCertificacoes, id=pkk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    form = PessoaVinculadaCarreiraCertificacoesForm(request.POST or None, request.FILES or None, instance=certificacao, initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Certificação editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formadores_certificacoes"))

    context = {
        "user": user,
        'pessoa_vinculada': pessoa_vinculada,
        "form": form,
        "carreira_certificacoes": carreira_certificacoes,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/em/secform/formadores/certificacoes/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formadores_certificacoes_apagar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    certificacao = get_object_or_404(PessoaVinculadaCarreiraCertificacoes, user=pk, id=pkk).delete()
    context = {
        'user': user,
        'certificacao': certificacao,
    }
    return HttpResponseRedirect(reverse("em_secform_formadores_certificacoes"))


# CERTIFICAÇÕES - GESTÃO

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_gestao_certificacoes(request):
    lista_certificacoes = Certificacoes.objects.all()
    form = CertificacoesForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Certificação adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_gestao_certificacoes"))

    context = {
        "lista_certificacoes": lista_certificacoes,
        "form": form,
    }

    return render(request, 'gestao/em/secform/formadores/certificacoes/gestao/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_gestao_certificacoes_editar(request, pk=None):
    lista_certificacoes = Certificacoes.objects.all()
    certificacao = get_object_or_404(Certificacoes, id=pk)
    form = CertificacoesForm(request.POST or None, request.FILES or None, instance=certificacao)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Certificação editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_gestao_certificacoes"))

    context = {
        "lista_certificacoes": lista_certificacoes,
        "form": form,
    }

    return render(request, 'gestao/em/secform/formadores/certificacoes/gestao/editar.html', context)


# INSTALAÇÕES

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_instalacoes(request):
    context = {}
    return render(request, 'gestao/em/secform/instalacoes/index.html', context)


# INSTALAÇÕES - SALAS DE AULAS

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_instalacoes_salas_aulas(request):
    context = {}
    return render(request, 'gestao/em/secform/instalacoes/salas_aulas/index.html', context)


# Entidade que assina os cetificados

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_entidade_assina_certificados_editar(request):
    entidade = get_object_or_404(EntidadeAssinaCertificados, id=1)
    form = FormandosEntidadeAssinaCertificadosForm(request.POST or None, request.FILES or None, instance=entidade)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entidade editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_formandos"))

    context = {
        "entidade": entidade,
        "form": form,
    }

    return render(request, 'gestao/em/secform/formandos/entidade_assina_certificados.html', context)


# UEO Origem

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_ueo_origem(request):
    ueos = FormandosUEOOrigem.objects.all()
    adicionar = 1
    form = FormandosUEOOrigemForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'UEO adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_ueo_origem"))

    context = {
        "adicionar": adicionar,
        "ueos": ueos,
        "form": form,
    }

    return render(request, 'gestao/em/secform/formandos/ueo_origem.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_ueo_origem_editar(request, pk=None):
    ueos = FormandosUEOOrigem.objects.all()
    ueo = get_object_or_404(FormandosUEOOrigem, id=pk)
    editar = 1
    form = FormandosUEOOrigemForm(request.POST or None, request.FILES or None, instance=ueo)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'UEO editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_ueo_origem"))

    context = {
        "editar": editar,
        "ueo": ueo,
        "ueos": ueos,
        "form": form,
    }

    return render(request, 'gestao/em/secform/formandos/ueo_origem.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_ueo_origem_apagar(request, pk=None):
    ueo = get_object_or_404(FormandosUEOOrigem, id=pk).delete()
    context = {
        'ueo': ueo,
    }
    return HttpResponseRedirect(reverse("em_secform_ueo_origem"))


# Férias Escolares

@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_ferias_escolares(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    ferias_escolares = FeriasEscolares.objects.all().order_by('data_inicio')
    adicionar = 1
    form = FeriasEscolaresForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Férias Escolares adicionadas com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_ferias_escolares"))

    context = {
        "feriados_anuais": feriados_anuais,
        "adicionar": adicionar,
        "ferias_escolares": ferias_escolares,
        "form": form,
    }

    return render(request, 'gestao/em/secform/ferias_escolares.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_ferias_escolares_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    ferias_escolares = FeriasEscolares.objects.all()
    ferias = get_object_or_404(FeriasEscolares, id=pk)
    editar = 1
    form = FeriasEscolaresForm(request.POST or None, request.FILES or None, instance=ferias)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Férias Escolares editadas com sucesso!')
        return HttpResponseRedirect(reverse("em_secform_ferias_escolares"))

    context = {
        "feriados_anuais": feriados_anuais,
        "editar": editar,
        "ferias_escolares": ferias_escolares,
        "ferias": ferias,
        "form": form,
    }

    return render(request, 'gestao/em/secform/ferias_escolares.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_ferias_escolares_apagar(request, pk=None):
    ferias = get_object_or_404(FeriasEscolares, id=pk).delete()
    context = {
        'ferias': ferias,
    }
    return HttpResponseRedirect(reverse("em_secform_ferias_escolares"))


# Cartões de Acesso/Parqueamento


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_sargento_formacao, login_url='/acesso_negado/')
def em_secform_formandos_cartoes_acesso_parqueamento(request):
    hoje = timezone.now().date()

    formandos_vinculados = FormandosPerfil.objects.all().order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')
    formandos_nao_vinculados = FormandosPerfil.objects.all().order_by('user_nao_vinculado__posto_categoria_civil__ordem')

    formacao = FormandosFormacaoEmCurso.objects.filter(
        Q(formacao_em_curso__pfa__data_inicio__lte=hoje) &
        Q(formacao_em_curso__pfa__data_fim__gte=hoje)
    )

    context = {
        "formacao": formacao,
        "formandos_vinculados": formandos_vinculados,
        "formandos_nao_vinculados": formandos_nao_vinculados,
    }

    return render(request, 'gestao/em/secform/formandos/cartoes_acesso_parqueamento.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_adicionar_utlizadores, login_url='/acesso_negado/')
def em_secform_formandos_lista_pessoas_adicionar(request):
    context = {}

    last_id = User.objects.latest('id')
    last_id_m1 = last_id.id + 1

    if request.method == 'POST':
        form = UserForm(request.POST)
        context['titulo'] = 'Adicionar Conta'
        context['form'] = form

        if form.is_valid():
            form.save()
            messages.success(request, 'Utilizador adicionado com sucesso!')

            return HttpResponseRedirect(reverse("em_secform_formandos_lista_pessoas_dados_biograficos_geral_editar", kwargs={'pk': last_id_m1}))
        else:
            return render(request, 'gestao/em/secform/formandos/administracao/utilizadores/adicionar.html', context)

    else:
        form = UserForm()
        context['form'] = form
        return render(request, 'gestao/em/secform/formandos/administracao/utilizadores/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_adicionar_utlizadores, login_url='/acesso_negado/')
def em_secform_formandos_lista_pessoas_dados_biograficos_geral_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada_geral = get_object_or_404(PessoaVinculada, id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaSFForm(request.POST, instance=pessoa_vinculada_geral)
        if form.is_valid():
            form.save()
            messages.success(request, 'Dados biográficos gerais editados com sucesso!')
            return HttpResponseRedirect(
                reverse("em_secform_formandos_lista_pessoas_dados_biograficos_identificacao_editar", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada_geral,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
            return render(request,
                          'gestao/em/secform/formandos/administracao/utilizadores/dados_biograficos_geral_editar.html',
                          context)
    else:
        form = PessoaVinculadaSFForm(instance=pessoa_vinculada_geral)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada_geral,
            'form': form,
            "feriados_anuais": feriados_anuais,
        }
        return render(request,
                      'gestao/em/secform/formandos/administracao/utilizadores/dados_biograficos_geral_editar.html',
                      context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_adicionar_utlizadores, login_url='/acesso_negado/')
def em_secform_formandos_lista_pessoas_pessoas_nao_vinculadas_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_nao_vinculada = get_object_or_404(PessoaNaoVinculada, id=pk)
    if request.method == 'POST':
        form = PessoaNaoVinculadaForm(request.POST, instance=pessoa_nao_vinculada)
        if form.is_valid():
            form.save()
            messages.success(request, 'Dados editados com sucesso!')
            return HttpResponseRedirect(
                reverse("em_secform_formandos_lista_pessoas"))
        else:
            context = {
                'user': user,
                'pessoa_nao_vinculada': pessoa_nao_vinculada,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
            return render(request, 'gestao/em/secform/formandos/administracao/utilizadores/nao_vinculada_editar.html', context)
    else:
        form = PessoaNaoVinculadaForm(instance=pessoa_nao_vinculada)
        context = {
            'user': user,
            'pessoa_nao_vinculada': pessoa_nao_vinculada,
            'form': form,
            "feriados_anuais": feriados_anuais,
        }
        return render(request, 'gestao/em/secform/formandos/administracao/utilizadores/nao_vinculada_editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_adicionar_utlizadores, login_url='/acesso_negado/')
def em_secform_formandos_lista_pessoas_dados_biograficos_identificacao_editar(request, pk=None):
    numero_ordem_mais_alto = PessoaVinculadaIdentificacao.objects.filter(Q(situacao_atual__situacao_atual="Ativo")).aggregate(Max('numero_ordem'))
    lista_numeros_ordem = PessoaVinculadaIdentificacao.objects.filter(Q(situacao_atual__situacao_atual="Ativo") & Q(numero_ordem__isnull=False)).order_by('numero_ordem')

    feriados_anuais = FeriadosGlobal.objects.all()
    lista_antiguidades = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_identificacao = get_object_or_404(PessoaVinculadaIdentificacao, id=pk)

    if request.method == 'POST':
        form = PessoaVinculadaIdentificacaoSFForm(request.POST, instance=pessoa_vinculada_identificacao)
        if form.is_valid():
            form.save()
            messages.success(request, 'Elementos de identificação editados com sucesso!')
            return HttpResponseRedirect(reverse("em_secform_formandos_lista_pessoas_dados_biograficos_colocacao_editar", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'pessoa_vinculada_identificacao': pessoa_vinculada_identificacao,
                'form': form,
                "feriados_anuais": feriados_anuais,
                'numero_ordem_mais_alto': numero_ordem_mais_alto,
                'lista_numeros_ordem': lista_numeros_ordem,
            }
        return render(request,
                      'gestao/em/secform/formandos/administracao/utilizadores/dados_biograficos_identificacao_editar.html',
                      context)
    else:
        form = PessoaVinculadaIdentificacaoSFForm(instance=pessoa_vinculada_identificacao)
        context = {
            'lista_antiguidades': lista_antiguidades,
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'pessoa_vinculada_identificacao': pessoa_vinculada_identificacao,
            'form': form,
            "feriados_anuais": feriados_anuais,
            'numero_ordem_mais_alto': numero_ordem_mais_alto,
            'lista_numeros_ordem': lista_numeros_ordem,
        }
        return render(request,
                      'gestao/em/secform/formandos/administracao/utilizadores/dados_biograficos_identificacao_editar.html',
                      context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_adicionar_utlizadores, login_url='/acesso_negado/')
def em_secform_formandos_lista_pessoas_dados_biograficos_colocacao_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_colocacao_geral = get_object_or_404(PessoaVinculadaColocacaoGeral, id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaColocacaoGeralSFForm(request.POST, instance=pessoa_vinculada_colocacao_geral)
        if form.is_valid():
            form.save()
            messages.success(request, 'Colocação editada com sucesso!')
            return HttpResponseRedirect(reverse("em_secform_formandos_lista_pessoas"))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
        return render(request,
                      'gestao/em/secform/formandos/administracao/utilizadores/dados_biograficos_colocacao_editar.html',
                      context)
    else:
        form = PessoaVinculadaColocacaoGeralSFForm(instance=pessoa_vinculada_colocacao_geral)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'form': form,
        }
        return render(request,
                      'gestao/em/secform/formandos/administracao/utilizadores/dados_biograficos_colocacao_editar.html',
                      context)


def numero_por_extenso(n):
    # Define os números básicos por extenso
    unidades = ["", "um", "dois", "três", "quatro", "cinco", "seis", "sete", "oito", "nove"]
    especiais = ["dez", "onze", "doze", "treze", "quatorze", "quinze", "dezesseis", "dezessete", "dezoito", "dezenove"]
    dezenas = ["", "", "vinte", "trinta", "quarenta", "cinquenta", "sessenta", "setenta", "oitenta", "noventa"]
    centenas = ["", "cento", "duzentos", "trezentos", "quatrocentos", "quinhentos", "seiscentos", "setecentos", "oitocentos", "novecentos"]

    # Verifica o intervalo e retorna os números básicos
    if 0 <= n < 10:
        return unidades[n]
    elif 10 <= n < 20:
        return especiais[n - 10]
    elif 20 <= n < 100:
        unidade = n % 10
        dezena = n // 10
        if unidade == 0:
            return dezenas[dezena]
        else:
            return f"{dezenas[dezena]} e {unidades[unidade]}"
    elif 100 <= n < 1000:
        unidade = n % 10
        dezena = (n // 10) % 10
        centena = n // 100
        if n == 100:
            return "cem"
        elif dezena == 0 and unidade == 0:
            return centenas[centena]
        else:
            resto = numero_por_extenso(n % 100)  # Chama recursivamente para dezenas e unidades
            return f"{centenas[centena]} e {resto}"
    elif n == 1000:
        return "mil"
    else:
        return "Número fora do intervalo"


@login_required(login_url="/login/")
@user_passes_test(admin_em_secform_formacao, login_url='/acesso_negado/')
def em_secform_formandos_formacao_relatorio_final(request):
    final = 1
    feriados_anuais = FeriadosGlobal.objects.all()
    data = request.GET.get('data')
    get_formacao = request.GET.get('formacao')

    if data != '' and data is not None:
        data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    if get_formacao != '' and get_formacao is not None:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=get_formacao)).last()
        formacao_em_curso = get_object_or_404(FormacaoEmCurso, pk=get_formacao)
        formacao_form = FormacaoEmCursoPFAForm(request.POST or None, instance=formacao_em_curso)

        if request.method == "POST" and formacao_form.is_valid():
            formacao_form.save()
            # Inclui ambos os parâmetros (formacao e data) na URL de redirecionamento
            return redirect(f"{request.path_info}?formacao={get_formacao}&data={data}")
    else:
        formacao = FormandosFormacaoEmCurso.objects.filter(Q(formacao_em_curso=0)).last()
        formacao_em_curso = None
        formacao_form = None

    if data_convertida.month == 12:
        dec = 1
    else:
        dec = 0

    formandos = PessoaVinculada.objects.filter(
        Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
        Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    formandos_filter = FormacaoEmCursoFilter(request.GET, queryset=formandos)

    if get_formacao != '' and get_formacao is not None:

        formandos_vinculados = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate")))

        formandos_nao_vinculados = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            (Q(aumento_abate="") | Q(aumento_abate__isnull=True) | Q(aumento_abate="Abate")))

        nr_formandos_vinculados = formandos_vinculados.count()
        nr_formandos_nao_vinculados = formandos_nao_vinculados.count()

        nr_total_formandos = nr_formandos_vinculados + nr_formandos_nao_vinculados

        # CONTAGENS

        oficiais = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        instrutores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        monitores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        professores = FormacaoEmCursoFormadores.objects.filter(Q(formacao_em_curso=get_formacao) & Q(formador_externo_id__isnull=False)).annotate(Count('formador_externo_id', distinct=True)).count()
        professores_oficiais = professores + oficiais
        total_ministrar_instrucao = oficiais + instrutores + monitores + professores

        qp = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QP") & Q(formacao_em_curso=get_formacao)).count()
        qpce = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QPCE") & Q(formacao_em_curso=get_formacao)).count()
        rc = FormandosFormacaoEmCurso.objects.filter((Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC") | Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV")) & Q(formacao_em_curso=get_formacao)).count()

        fonte_exercito = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Exército") & Q(formacao_em_curso=get_formacao)).count()
        fonte_forca_aerea = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Força Aérea") & Q(formacao_em_curso=get_formacao)).count()
        fonte_marinha = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Marinha") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gnr = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GNR") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gf = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GF") & Q(formacao_em_curso=get_formacao)).count()
        fonte_psp = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="PSP") & Q(formacao_em_curso=get_formacao)).count()

        nr_formandos_oficiais_exercito = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__formando_perfil__ramo_fonte="Exército") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_oficiais_mar = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__formando_perfil__ramo_fonte="Marinha") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_oficiais_fa = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__formando_perfil__ramo_fonte="Força Aérea") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_sargentos_exercito = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__formando_perfil__ramo_fonte="Exército") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_sargentos_mar = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__formando_perfil__ramo_fonte="Marinha") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_sargentos_fa = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__formando_perfil__ramo_fonte="Força Aérea") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pracas_exercito = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__formando_perfil__ramo_fonte="Exército") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pracas_mar = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__formando_perfil__ramo_fonte="Marinha") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pracas_fa = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__formando_perfil__ramo_fonte="Força Aérea") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_gnr = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__ramo_fonte="GNR") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_gf = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__ramo_fonte="GF") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_psp = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__ramo_fonte="PSP") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_inf = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="INF") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_art = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="ART") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_cav = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="CAV") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_eng = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="ENG") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_tm = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="TM") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_admmil = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="ADM MIL") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_ssaude = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="S.SÁUDE") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_smat = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="S.MAT") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_sge = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="SGE") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_bfanf = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="BFANF") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pq = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="PQ") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_pessec = FormandosFormacaoEmCurso.objects.filter(
            Q(user__formando_perfil__arma_servico="PESSEC") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_rc = FormandosFormacaoEmCurso.objects.filter(
            (Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC") |
             Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV")) &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_vinculados_civis = FormandosFormacaoEmCurso.objects.filter(
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_nao_vinculados_civis = FormandosFormacaoEmCurso.objects.filter(
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_civis = nr_formandos_vinculados_civis + nr_formandos_nao_vinculados_civis

        nr_formandos_vinculados_aumentos = FormandosFormacaoEmCurso.objects.filter(
            Q(aumento_abate="Aumento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_nao_vinculados_aumentos = FormandosFormacaoEmCurso.objects.filter(
            Q(aumento_abate="Aumento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_total_formandos_aumentos = nr_formandos_vinculados_aumentos + nr_formandos_nao_vinculados_aumentos

        nr_formandos_vinculados_abates = FormandosFormacaoEmCurso.objects.filter(
            Q(aumento_abate="Abate") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_formandos_nao_vinculados_abates = FormandosFormacaoEmCurso.objects.filter(
            Q(aumento_abate="Abate") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_total_formandos_abates = nr_formandos_vinculados_abates + nr_formandos_nao_vinculados_abates

        nr_formandos_soma = nr_total_formandos + nr_total_formandos_aumentos - nr_total_formandos_abates

        nr_total_formandos_vinculados_com_aproveitamento = FormandosFormacaoEmCurso.objects.filter(
            Q(aproveitamento="Com Aproveitamento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            ~Q(aumento_abate="Abate")
        ).count()

        nr_total_formandos_nao_vinculados_com_aproveitamento = FormandosFormacaoEmCurso.objects.filter(
            Q(aproveitamento="Com Aproveitamento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            ~Q(aumento_abate="Abate")
        ).count()

        nr_total_formandos_com_aproveitamento = nr_total_formandos_vinculados_com_aproveitamento + nr_total_formandos_nao_vinculados_com_aproveitamento

        nr_total_formandos_vinculados_sem_aproveitamento = FormandosFormacaoEmCurso.objects.filter(
            Q(aproveitamento="Sem Aproveitamento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=True) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_total_formandos_nao_vinculados_sem_aproveitamento = FormandosFormacaoEmCurso.objects.filter(
            Q(aproveitamento="Sem Aproveitamento") &
            Q(formacao_em_curso=get_formacao) &
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) &
            Q(formacao_em_curso__pfa__data_fim__gte=data_convertida.date())
        ).count()

        nr_total_formandos_sem_aproveitamento = nr_total_formandos_vinculados_sem_aproveitamento + nr_total_formandos_nao_vinculados_sem_aproveitamento

        formandos_com_ap_pag_1 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[:20]

        formandos_nao_vinculados_com_ap_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso=get_formacao) &
            Q(aproveitamento="Com Aproveitamento")
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[:20]

        formandos_com_ap_pag_2 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[20:40]

        formandos_com_ap_pag_3 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[40:60]

        formandos_com_ap_pag_4 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[60:80]

        formandos_com_ap_pag_5 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[80:100]

        formandos_com_ap_pag_6 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[100:120]

        linhas_extra_com_ap_pag_1 = 20 - formandos_com_ap_pag_1.count() - formandos_nao_vinculados_com_ap_pag_1.count()
        loop_linhas_extra_com_ap_pag_1 = range(1, linhas_extra_com_ap_pag_1)
        linhas_extra_com_ap_pag_2 = 20 - formandos_com_ap_pag_2.count()
        loop_linhas_extra_com_ap_pag_2 = range(1, linhas_extra_com_ap_pag_2)
        linhas_extra_com_ap_pag_3 = 20 - formandos_com_ap_pag_3.count()
        loop_linhas_extra_com_ap_pag_3 = range(1, linhas_extra_com_ap_pag_3)
        linhas_extra_com_ap_pag_4 = 20 - formandos_com_ap_pag_4.count()
        loop_linhas_extra_com_ap_pag_4 = range(1, linhas_extra_com_ap_pag_4)
        linhas_extra_com_ap_pag_5 = 20 - formandos_com_ap_pag_5.count()
        loop_linhas_extra_com_ap_pag_5 = range(1, linhas_extra_com_ap_pag_5)
        linhas_extra_com_ap_pag_6 = 20 - formandos_com_ap_pag_6.count()
        loop_linhas_extra_com_ap_pag_6 = range(1, linhas_extra_com_ap_pag_6)

        formandos_sem_ap_pag_1 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[:20]

        formandos_nao_vinculados_sem_ap_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(formacao_em_curso=get_formacao) &
            Q(aproveitamento="Sem Aproveitamento")
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[:20]

        formandos_sem_ap_pag_2 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[20:40]

        formandos_sem_ap_pag_3 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[40:60]

        formandos_sem_ap_pag_4 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[60:80]

        formandos_sem_ap_pag_5 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[80:100]

        formandos_sem_ap_pag_6 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__formacao_em_curso=get_formacao) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')[100:120]

        linhas_extra_sem_ap_pag_1 = 20 - formandos_sem_ap_pag_1.count() - formandos_nao_vinculados_sem_ap_pag_1.count()
        loop_linhas_extra_sem_ap_pag_1 = range(1, linhas_extra_sem_ap_pag_1)
        linhas_extra_sem_ap_pag_2 = 20 - formandos_sem_ap_pag_2.count()
        loop_linhas_extra_sem_ap_pag_2 = range(1, linhas_extra_sem_ap_pag_2)
        linhas_extra_sem_ap_pag_3 = 20 - formandos_sem_ap_pag_3.count()
        loop_linhas_extra_sem_ap_pag_3 = range(1, linhas_extra_sem_ap_pag_3)
        linhas_extra_sem_ap_pag_4 = 20 - formandos_sem_ap_pag_4.count()
        loop_linhas_extra_sem_ap_pag_4 = range(1, linhas_extra_sem_ap_pag_4)
        linhas_extra_sem_ap_pag_5 = 20 - formandos_sem_ap_pag_5.count()
        loop_linhas_extra_sem_ap_pag_5 = range(1, linhas_extra_sem_ap_pag_5)
        linhas_extra_sem_ap_pag_6 = 20 - formandos_sem_ap_pag_6.count()
        loop_linhas_extra_sem_ap_pag_6 = range(1, linhas_extra_sem_ap_pag_6)

        if nr_total_formandos_com_aproveitamento > 20:
            pag_com_ap_2 = 1
        else:
            pag_com_ap_2 = 0

        if nr_total_formandos_com_aproveitamento > 40:
            pag_com_ap_3 = 1
        else:
            pag_com_ap_3 = 0

        if nr_total_formandos_com_aproveitamento > 60:
            pag_com_ap_4 = 1
        else:
            pag_com_ap_4 = 0

        if nr_total_formandos_com_aproveitamento > 80:
            pag_com_ap_5 = 1
        else:
            pag_com_ap_5 = 0

        if nr_total_formandos_com_aproveitamento > 100:
            pag_com_ap_6 = 1
        else:
            pag_com_ap_6 = 0

        if nr_total_formandos_sem_aproveitamento > 20:
            pag_sem_ap_2 = 1
        else:
            pag_sem_ap_2 = 0

        if nr_total_formandos_sem_aproveitamento > 40:
            pag_sem_ap_3 = 1
        else:
            pag_sem_ap_3 = 0

        if nr_total_formandos_sem_aproveitamento > 60:
            pag_sem_ap_4 = 1
        else:
            pag_sem_ap_4 = 0

        if nr_total_formandos_sem_aproveitamento > 80:
            pag_sem_ap_5 = 1
        else:
            pag_sem_ap_5 = 0

        if nr_total_formandos_sem_aproveitamento > 100:
            pag_sem_ap_6 = 1
        else:
            pag_sem_ap_6 = 0

        oficiais = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        instrutores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        monitores = FormacaoEmCursoFormadores.objects.filter(Q(formador_interno__formador__user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(formacao_em_curso=get_formacao) & Q(formador_interno_id__isnull=False)).annotate(Count('formador_interno_id', distinct=True)).count()
        professores = FormacaoEmCursoFormadores.objects.filter(Q(formacao_em_curso=get_formacao) & Q(formador_externo_id__isnull=False)).annotate(Count('formador_externo_id', distinct=True)).count()
        professores_oficiais = professores + oficiais

        qp = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QP") & Q(formacao_em_curso=get_formacao)).count()
        qpce = FormandosFormacaoEmCurso.objects.filter(Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="QPCE") & Q(formacao_em_curso=get_formacao)).count()
        rc = FormandosFormacaoEmCurso.objects.filter((Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC") | Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV")) & Q(formacao_em_curso=get_formacao)).count()

        fonte_exercito = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Exército") & Q(formacao_em_curso=get_formacao)).count()
        fonte_forca_aerea = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Força Aérea") & Q(formacao_em_curso=get_formacao)).count()
        fonte_marinha = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="Marinha") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gnr = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GNR") & Q(formacao_em_curso=get_formacao)).count()
        fonte_gf = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="GF") & Q(formacao_em_curso=get_formacao)).count()
        fonte_psp = FormandosFormacaoEmCurso.objects.filter(Q(user__formando_perfil__ramo_fonte="PSP") & Q(formacao_em_curso=get_formacao)).count()

    else:
        total_ministrar_instrucao = 0
        nr_total_formandos_com_aproveitamento = 0
        nr_total_formandos_sem_aproveitamento = 0

        nr_formandos_oficiais_exercito = 0
        nr_formandos_sargentos_exercito = 0
        nr_formandos_pracas_exercito = 0
        nr_formandos_oficiais_fa = 0
        nr_formandos_sargentos_fa = 0
        nr_formandos_pracas_fa = 0
        nr_formandos_oficiais_mar = 0
        nr_formandos_sargentos_mar = 0
        nr_formandos_pracas_mar = 0
        nr_formandos_gnr = 0
        nr_formandos_gf = 0
        nr_formandos_psp = 0

        nr_formandos_inf = 0
        nr_formandos_art = 0
        nr_formandos_cav = 0
        nr_formandos_eng = 0
        nr_formandos_tm = 0
        nr_formandos_admmil = 0
        nr_formandos_ssaude = 0
        nr_formandos_smat = 0
        nr_formandos_sge = 0
        nr_formandos_bfanf = 0
        nr_formandos_pq = 0
        nr_formandos_pessec = 0

        nr_formandos_rc = 0
        nr_formandos_civis = 0
        nr_total_formandos = 0
        professores_oficiais = 0
        instrutores = 0
        monitores = 0

        qp = 0
        qpce = 0
        rc = 0

        fonte_exercito = 0
        fonte_forca_aerea = 0
        fonte_marinha = 0
        fonte_gnr = 0
        fonte_gf = 0
        fonte_psp = 0

        nr_total_formandos_aumentos = 0
        nr_total_formandos_abates = 0
        nr_formandos_soma = 0

        pag_com_ap_2 = 0
        pag_com_ap_3 = 0
        pag_com_ap_4 = 0
        pag_com_ap_5 = 0
        pag_com_ap_6 = 0

        pag_sem_ap_2 = 0
        pag_sem_ap_3 = 0
        pag_sem_ap_4 = 0
        pag_sem_ap_5 = 0
        pag_sem_ap_6 = 0

        loop_linhas_extra_com_ap_pag_1 = 0
        loop_linhas_extra_com_ap_pag_2 = 0
        loop_linhas_extra_com_ap_pag_3 = 0
        loop_linhas_extra_com_ap_pag_4 = 0
        loop_linhas_extra_com_ap_pag_5 = 0
        loop_linhas_extra_com_ap_pag_6 = 0

        loop_linhas_extra_sem_ap_pag_1 = 0
        loop_linhas_extra_sem_ap_pag_2 = 0
        loop_linhas_extra_sem_ap_pag_3 = 0
        loop_linhas_extra_sem_ap_pag_4 = 0
        loop_linhas_extra_sem_ap_pag_5 = 0
        loop_linhas_extra_sem_ap_pag_6 = 0

        formandos_com_ap_pag_1 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_nao_vinculados_com_ap_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(aproveitamento="Com Aproveitamento")
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')

        formandos_com_ap_pag_2 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_com_ap_pag_3 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_com_ap_pag_4 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_com_ap_pag_5 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_com_ap_pag_6 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Com Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_1 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_nao_vinculados_sem_ap_pag_1 = FormandosFormacaoEmCurso.objects.filter(
            Q(user_nao_vinculado__isnull=False) &
            Q(aproveitamento="Sem Aproveitamento")
        ).order_by('user_nao_vinculado__posto_categoria_civil__ordem')[:20]

        formandos_sem_ap_pag_2 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_3 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_4 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_5 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

        formandos_sem_ap_pag_6 = PessoaVinculada.objects.filter(
            Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=data_convertida.date()) & Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=data_convertida.date()) &
            Q(user__formando_formacao_em_curso__aproveitamento="Sem Aproveitamento")
        ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    if get_formacao != '' and get_formacao is not None:
        fme = FormacaoEmCurso.objects.get(id=get_formacao)
        fmc_pfa_id = fme.pfa_id
        pfac = PFACursos.objects.get(id=fmc_pfa_id)
        pfac_of_id = pfac.oferta_formativa_id
    else:
        pfac_of_id = 0

    total_horas_diurno_teoria = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_diurno_teoria'))['tempo_formacao_diurno_teoria__sum'] or 0
    total_horas_diurno_pratica = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_diurno_pratica'))['tempo_formacao_diurno_pratica__sum'] or 0
    total_horas_noturno_teorico = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_noturno_teoria'))['tempo_formacao_noturno_teoria__sum'] or 0
    total_horas_noturno_pratica = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_noturno_pratica'))['tempo_formacao_noturno_pratica__sum'] or 0
    total_horas_nao_presencial = Modulos.objects.filter(oferta_formativa_id=pfac_of_id).aggregate(Sum('tempo_formacao_nao_presencial'))['tempo_formacao_nao_presencial__sum'] or 0
    total_horas = total_horas_diurno_teoria + total_horas_diurno_pratica + total_horas_noturno_teorico + total_horas_noturno_pratica + total_horas_nao_presencial

    perfis = FormandosPerfil.objects.all()
    classificacoes = FormandosFormacaoEmCurso.objects.all()
    id_formacao_em_curso = int(get_formacao)

    nr_formandos_soma_texto = numero_por_extenso(nr_formandos_soma)
    nr_total_formandos_com_aproveitamento_texto = numero_por_extenso(nr_total_formandos_com_aproveitamento)
    total_horas_texto = numero_por_extenso(total_horas)
    total_ministrar_instrucao_texto = numero_por_extenso(total_ministrar_instrucao)

    context = {
        'nr_formandos_soma_texto': nr_formandos_soma_texto,
        'nr_total_formandos_com_aproveitamento_texto': nr_total_formandos_com_aproveitamento_texto,
        'total_horas_texto': total_horas_texto,
        'total_ministrar_instrucao': total_ministrar_instrucao,
        'total_ministrar_instrucao_texto': total_ministrar_instrucao_texto,
        'formacao_form': formacao_form,

        'final': final,
        'formandos': formandos,
        'formacao': formacao,
        'id_formacao_em_curso': id_formacao_em_curso,
        'data_convertida': data_convertida,
        'formandos_filter': formandos_filter,
        'feriados_anuais': feriados_anuais,
        'dec': dec,

        'perfis': perfis,
        'classificacoes': classificacoes,

        'nr_total_formandos_com_aproveitamento': nr_total_formandos_com_aproveitamento,
        'nr_total_formandos_sem_aproveitamento': nr_total_formandos_sem_aproveitamento,

        'nr_formandos_oficiais_exercito': nr_formandos_oficiais_exercito,
        'nr_formandos_sargentos_exercito': nr_formandos_sargentos_exercito,
        'nr_formandos_pracas_exercito': nr_formandos_pracas_exercito,
        'nr_formandos_oficiais_fa': nr_formandos_oficiais_fa,
        'nr_formandos_sargentos_fa': nr_formandos_sargentos_fa,
        'nr_formandos_pracas_fa': nr_formandos_pracas_fa,
        'nr_formandos_oficiais_mar': nr_formandos_oficiais_mar,
        'nr_formandos_sargentos_mar': nr_formandos_sargentos_mar,
        'nr_formandos_pracas_mar': nr_formandos_pracas_mar,
        'nr_formandos_gnr': nr_formandos_gnr,
        'nr_formandos_gf': nr_formandos_gf,
        'nr_formandos_psp': nr_formandos_psp,
        'nr_formandos_rc': nr_formandos_rc,
        'nr_formandos_civis': nr_formandos_civis,

        'nr_formandos_inf': nr_formandos_inf,
        'nr_formandos_art': nr_formandos_art,
        'nr_formandos_cav': nr_formandos_cav,
        'nr_formandos_eng': nr_formandos_eng,
        'nr_formandos_tm': nr_formandos_tm,
        'nr_formandos_admmil': nr_formandos_admmil,
        'nr_formandos_ssaude': nr_formandos_ssaude,
        'nr_formandos_smat': nr_formandos_smat,
        'nr_formandos_sge': nr_formandos_sge,
        'nr_formandos_bfanf': nr_formandos_bfanf,
        'nr_formandos_pq': nr_formandos_pq,
        'nr_formandos_pessec': nr_formandos_pessec,
        'nr_total_formandos': nr_total_formandos,

        'nr_total_formandos_aumentos': nr_total_formandos_aumentos,
        'nr_total_formandos_abates': nr_total_formandos_abates,
        'nr_formandos_soma': nr_formandos_soma,

        'total_horas': total_horas,
        'professores_oficiais': professores_oficiais,
        'instrutores': instrutores,
        'monitores': monitores,

        'qp': qp,
        'qpce': qpce,
        'rc': rc,

        'fonte_exercito': fonte_exercito,
        'fonte_forca_aerea': fonte_forca_aerea,
        'fonte_marinha': fonte_marinha,
        'fonte_gnr': fonte_gnr,
        'fonte_gf': fonte_gf,
        'fonte_psp': fonte_psp,

        'formandos_com_ap_pag_1': formandos_com_ap_pag_1,
        'formandos_nao_vinculados_com_ap_pag_1': formandos_nao_vinculados_com_ap_pag_1,
        'formandos_com_ap_pag_2': formandos_com_ap_pag_2,
        'formandos_com_ap_pag_3': formandos_com_ap_pag_3,
        'formandos_com_ap_pag_4': formandos_com_ap_pag_4,
        'formandos_com_ap_pag_5': formandos_com_ap_pag_5,
        'formandos_com_ap_pag_6': formandos_com_ap_pag_6,

        'formandos_sem_ap_pag_1': formandos_sem_ap_pag_1,
        'formandos_nao_vinculados_sem_ap_pag_1': formandos_nao_vinculados_sem_ap_pag_1,
        'formandos_sem_ap_pag_2': formandos_sem_ap_pag_2,
        'formandos_sem_ap_pag_3': formandos_sem_ap_pag_3,
        'formandos_sem_ap_pag_4': formandos_sem_ap_pag_4,
        'formandos_sem_ap_pag_5': formandos_sem_ap_pag_5,
        'formandos_sem_ap_pag_6': formandos_sem_ap_pag_6,

        'pag_com_ap_2': pag_com_ap_2,
        'pag_com_ap_3': pag_com_ap_3,
        'pag_com_ap_4': pag_com_ap_4,
        'pag_com_ap_5': pag_com_ap_5,
        'pag_com_ap_6': pag_com_ap_6,

        'pag_sem_ap_2': pag_sem_ap_2,
        'pag_sem_ap_3': pag_sem_ap_3,
        'pag_sem_ap_4': pag_sem_ap_4,
        'pag_sem_ap_5': pag_sem_ap_5,
        'pag_sem_ap_6': pag_sem_ap_6,

        'loop_linhas_extra_com_ap_pag_1': loop_linhas_extra_com_ap_pag_1,
        'loop_linhas_extra_com_ap_pag_2': loop_linhas_extra_com_ap_pag_2,
        'loop_linhas_extra_com_ap_pag_3': loop_linhas_extra_com_ap_pag_3,
        'loop_linhas_extra_com_ap_pag_4': loop_linhas_extra_com_ap_pag_4,
        'loop_linhas_extra_com_ap_pag_5': loop_linhas_extra_com_ap_pag_5,
        'loop_linhas_extra_com_ap_pag_6': loop_linhas_extra_com_ap_pag_6,

        'loop_linhas_extra_sem_ap_pag_1': loop_linhas_extra_sem_ap_pag_1,
        'loop_linhas_extra_sem_ap_pag_2': loop_linhas_extra_sem_ap_pag_2,
        'loop_linhas_extra_sem_ap_pag_3': loop_linhas_extra_sem_ap_pag_3,
        'loop_linhas_extra_sem_ap_pag_4': loop_linhas_extra_sem_ap_pag_4,
        'loop_linhas_extra_sem_ap_pag_5': loop_linhas_extra_sem_ap_pag_5,
        'loop_linhas_extra_sem_ap_pag_6': loop_linhas_extra_sem_ap_pag_6,
    }

    return render(request, 'gestao/em/secform/formandos/relatorio_final.html', context)
