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
from django.db.models import Sum
from django.db.models import Count
from django.db.models.functions import TruncMonth, TruncDay
import json
from django.http import JsonResponse
from modulos.infoboard.models import *
from django.shortcuts import get_object_or_404, render
from modulos.infoboard.models_cv19 import *
from django.db.models import Q
from modulos.infoboard.decorators import *
from modulos.infoboard.forms_cv19 import *
from modulos.infoboard.filters import *


# VISUALIZAÇÃO - PORTAL  EXTERNO


def cv19_visualizacao_portal_externo(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    data_next = data_convertida + timedelta(days=1)
    data_last = data_convertida - timedelta(days=1)

    total_nr_racao_combate = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_racao_combate'))['nr_racao_combate__sum']

    total_nr_tendas = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_tendas'))['nr_tendas__sum']

    total_nr_burros_mato = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_burros_mato'))['nr_burros_mato__sum']

    total_nr_camas = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_camas'))['nr_camas__sum']

    total_nr_sacos_cama = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_sacos_cama'))['nr_sacos_cama__sum']

    total_nr_mat_cl_8 = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_mat_cl_8'))['nr_mat_cl_8__sum']

    total_nr_viaturas = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_viaturas'))['nr_viaturas__sum']

    situacao_efetivo = CV19_SituacaoEfetivos.objects.filter(
        Q(data_hora__day=data_convertida.day) & Q(data_hora__month=data_convertida.month) & Q(
            data_hora__year=data_convertida.year))

    reforcos = CV19_Reforcos.objects.filter(
        Q(data_hora__day=data_convertida.day) & Q(data_hora__month=data_convertida.month) & Q(
            data_hora__year=data_convertida.year))

    cedencias = CV19_Cedencias.objects.filter(
        Q(data_hora__day=data_convertida.day) & Q(data_hora__month=data_convertida.month) & Q(
            data_hora__year=data_convertida.year))

    situacao_condutores = CV19_SituacaoCondutores.objects.filter(
        Q(data_hora__day=data_convertida.day) & Q(data_hora__month=data_convertida.month) & Q(
            data_hora__year=data_convertida.year))

    existencias = CV19_Existencias.objects.filter(
        Q(data_hora__day=data_convertida.day) & Q(data_hora__month=data_convertida.month) & Q(
            data_hora__year=data_convertida.year))

    servico_casernas = CV19_ServicoCasernas.objects.filter(
        Q(data_hora__day=data_convertida.day) & Q(data_hora__month=data_convertida.month) & Q(
            data_hora__year=data_convertida.year))

    recursos_empenhados = CV19_RecursosEmpenhados.objects.filter(
        ~Q(data_hora__date=data_convertida.date())
    ).order_by('data_hora')

    recursos_empenhados_hoje = CV19_RecursosEmpenhados.objects.filter(
        Q(data_hora__date=data_convertida.date())
    ).order_by('data_hora')

    material_classe_viii = CV19_MaterialClasseVIII.objects.filter(
        Q(data_hora__day=data_convertida.day) & Q(data_hora__month=data_convertida.month) & Q(
            data_hora__year=data_convertida.year))

    empenhamentos = CV19_Empenhamentos.objects.all().order_by('data_hora')

    poc = CV19_POC.objects.filter(
        Q(data_hora__day=data_convertida.day) & Q(data_hora__month=data_convertida.month) & Q(
            data_hora__year=data_convertida.year))

    servico_cam = CV19_ServicoCAM.objects.filter(
        Q(data_hora__day=data_convertida.day) & Q(data_hora__month=data_convertida.month) & Q(
            data_hora__year=data_convertida.year))

    cama_m1 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=1) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m1_ocupada = cama_m1.count() > 0

    cama_m2 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=2) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m2_ocupada = cama_m2.count() > 0

    cama_m3 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=3) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m3_ocupada = cama_m3.count() > 0

    cama_m4 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=4) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m4_ocupada = cama_m4.count() > 0

    cama_m5 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=5) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m5_ocupada = cama_m5.count() > 0

    cama_m6 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=6) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m6_ocupada = cama_m6.count() > 0

    cama_m7 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=7) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m7_ocupada = cama_m7.count() > 0

    cama_m8 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=8) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m8_ocupada = cama_m8.count() > 0

    cama_m9 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=9) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m9_ocupada = cama_m9.count() > 0

    cama_m10 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=10) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m10_ocupada = cama_m10.count() > 0

    cama_m11 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=11) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m11_ocupada = cama_m11.count() > 0

    cama_m12 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=12) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m12_ocupada = cama_m12.count() > 0

    cama_m13 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=13) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m13_ocupada = cama_m13.count() > 0

    cama_m14 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=14) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m14_ocupada = cama_m14.count() > 0

    cama_m15 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=15) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m15_ocupada = cama_m15.count() > 0

    cama_m16 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=16) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m16_ocupada = cama_m16.count() > 0

    cama_m17 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=17) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m17_ocupada = cama_m17.count() > 0

    cama_m18 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=18) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m18_ocupada = cama_m18.count() > 0

    cama_m19 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=19) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m19_ocupada = cama_m19.count() > 0

    cama_m20 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=20) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m20_ocupada = cama_m20.count() > 0

    cama_m21 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=21) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m21_ocupada = cama_m21.count() > 0

    cama_m22 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=22) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m22_ocupada = cama_m22.count() > 0

    cama_m23 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=23) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m23_ocupada = cama_m23.count() > 0

    cama_m24 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=24) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m24_ocupada = cama_m24.count() > 0

    cama_m25 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=25) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m25_ocupada = cama_m25.count() > 0

    cama_m26 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=26) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m26_ocupada = cama_m26.count() > 0

    cama_m27 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=27) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m27_ocupada = cama_m27.count() > 0

    cama_m28 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=28) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m28_ocupada = cama_m28.count() > 0

    cama_m29 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=29) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m29_ocupada = cama_m29.count() > 0

    cama_m30 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=30) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m30_ocupada = cama_m30.count() > 0

    cama_m31 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=31) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m31_ocupada = cama_m31.count() > 0

    cama_m32 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=32) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m32_ocupada = cama_m32.count() > 0

    cama_m33 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=33) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m33_ocupada = cama_m33.count() > 0

    cama_m34 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=34) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m34_ocupada = cama_m34.count() > 0

    cama_m35 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=35) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m35_ocupada = cama_m35.count() > 0

    cama_m36 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=36) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m36_ocupada = cama_m36.count() > 0

    cama_f1 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=1) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f1_ocupada = cama_f1.count() > 0

    cama_f2 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=2) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f2_ocupada = cama_f2.count() > 0

    cama_f3 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=3) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f3_ocupada = cama_f3.count() > 0

    cama_f4 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=4) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f4_ocupada = cama_f4.count() > 0

    cama_f5 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=5) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f5_ocupada = cama_f5.count() > 0

    cama_f6 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=6) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f6_ocupada = cama_f6.count() > 0

    cama_f7 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=7) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f7_ocupada = cama_f7.count() > 0

    cama_f8 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=8) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f8_ocupada = cama_f8.count() > 0

    cama_f9 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=9) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f9_ocupada = cama_f9.count() > 0

    cama_f10 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=10) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f10_ocupada = cama_f10.count() > 0

    cama_f11 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=11) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f11_ocupada = cama_f11.count() > 0

    cama_f12 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=12) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f12_ocupada = cama_f12.count() > 0

    cama_f13 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=13) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f13_ocupada = cama_f13.count() > 0

    cama_f14 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=14) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f14_ocupada = cama_f14.count() > 0

    cama_f15 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=15) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f15_ocupada = cama_f15.count() > 0

    cama_f16 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=16) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f16_ocupada = cama_f16.count() > 0

    cama_f17 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=17) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f17_ocupada = cama_f17.count() > 0

    cama_f18 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=18) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f18_ocupada = cama_f18.count() > 0

    cama_f19 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=19) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f19_ocupada = cama_f19.count() > 0

    cama_f20 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=20) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f20_ocupada = cama_f20.count() > 0

    cama_f21 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=21) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f21_ocupada = cama_f21.count() > 0

    cama_f22 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=22) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f22_ocupada = cama_f22.count() > 0

    cama_f23 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=23) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f23_ocupada = cama_f23.count() > 0

    cama_f24 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=24) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f24_ocupada = cama_f24.count() > 0

    cama_f25 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=25) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f25_ocupada = cama_f25.count() > 0

    cama_f26 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=26) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f26_ocupada = cama_f26.count() > 0

    cama_f27 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=27) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f27_ocupada = cama_f27.count() > 0

    cama_f28 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=28) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f28_ocupada = cama_f28.count() > 0

    cama_f29 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=29) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f29_ocupada = cama_f29.count() > 0

    cama_f30 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=30) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f30_ocupada = cama_f30.count() > 0

    cama_f31 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=31) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f31_ocupada = cama_f31.count() > 0

    cama_f32 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=32) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f32_ocupada = cama_f32.count() > 0

    cama_f33 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=33) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f33_ocupada = cama_f33.count() > 0

    cama_f34 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=34) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f34_ocupada = cama_f34.count() > 0

    cama_f35 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=35) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f35_ocupada = cama_f35.count() > 0

    cama_f36 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=36) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f36_ocupada = cama_f36.count() > 0

    quarto_qm1_ocupado = cama_m1_ocupada or cama_m2_ocupada or cama_m3_ocupada or cama_m4_ocupada or cama_m5_ocupada or cama_m6_ocupada
    quarto_qm2_ocupado = cama_m7_ocupada or cama_m8_ocupada or cama_m9_ocupada or cama_m10_ocupada or cama_m11_ocupada or cama_m12_ocupada
    quarto_qm3_ocupado = cama_m13_ocupada or cama_m14_ocupada or cama_m15_ocupada or cama_m16_ocupada or cama_m17_ocupada or cama_m18_ocupada
    quarto_qm4_ocupado = cama_m19_ocupada or cama_m20_ocupada or cama_m21_ocupada or cama_m22_ocupada or cama_m23_ocupada or cama_m24_ocupada
    quarto_qm5_ocupado = cama_m25_ocupada or cama_m26_ocupada or cama_m27_ocupada or cama_m28_ocupada or cama_m29_ocupada or cama_m30_ocupada
    quarto_qm6_ocupado = cama_m31_ocupada or cama_m32_ocupada or cama_m33_ocupada or cama_m34_ocupada or cama_m35_ocupada or cama_m36_ocupada

    quarto_qf1_ocupado = cama_f1_ocupada or cama_f2_ocupada or cama_f3_ocupada or cama_f4_ocupada or cama_f5_ocupada or cama_f6_ocupada
    quarto_qf2_ocupado = cama_f7_ocupada or cama_f8_ocupada or cama_f9_ocupada or cama_f10_ocupada or cama_f11_ocupada or cama_f12_ocupada
    quarto_qf3_ocupado = cama_f13_ocupada or cama_f14_ocupada or cama_f15_ocupada or cama_f16_ocupada or cama_f17_ocupada or cama_f18_ocupada
    quarto_qf4_ocupado = cama_f19_ocupada or cama_f20_ocupada or cama_f21_ocupada or cama_f22_ocupada or cama_f23_ocupada or cama_f24_ocupada
    quarto_qf5_ocupado = cama_f25_ocupada or cama_f26_ocupada or cama_f27_ocupada or cama_f28_ocupada or cama_f29_ocupada or cama_f30_ocupada
    quarto_qf6_ocupado = cama_f31_ocupada or cama_f32_ocupada or cama_f33_ocupada or cama_f34_ocupada or cama_f35_ocupada or cama_f36_ocupada

    caserna_m_ocupada = quarto_qm1_ocupado or quarto_qm2_ocupado or quarto_qm3_ocupado or quarto_qm4_ocupado or quarto_qm5_ocupado or quarto_qm6_ocupado
    caserna_f_ocupada = quarto_qf1_ocupado or quarto_qf2_ocupado or quarto_qf3_ocupado or quarto_qf4_ocupado or quarto_qf5_ocupado or quarto_qf6_ocupado

    caserna_m_camas_ocupadas = (
            cama_m1.count() + cama_m2.count() + cama_m3.count() + cama_m4.count() + cama_m5.count() + cama_m6.count() + cama_m7.count() + cama_m8.count() + cama_m9.count() + cama_m10.count() + cama_m11.count() + cama_m12.count() + cama_m13.count() + cama_m14.count() + cama_m15.count() + cama_m16.count() + cama_m17.count() + cama_m18.count() + cama_m19.count() + cama_m20.count() + cama_m21.count() + cama_m22.count() + cama_m23.count() + cama_m24.count() + cama_m25.count() + cama_m26.count() + cama_m27.count() + cama_m28.count() + cama_m29.count() + cama_m30.count() + cama_m31.count() + cama_m32.count() + cama_m33.count() + cama_m34.count() + cama_m35.count() + cama_m36.count())
    caserna_f_camas_ocupadas = (
            cama_f1.count() + cama_f2.count() + cama_f3.count() + cama_f4.count() + cama_f5.count() + cama_f6.count() + cama_f7.count() + cama_f8.count() + cama_f9.count() + cama_f10.count() + cama_f11.count() + cama_f12.count() + cama_f13.count() + cama_f14.count() + cama_f15.count() + cama_f16.count() + cama_f17.count() + cama_f18.count() + cama_f19.count() + cama_f20.count() + cama_f21.count() + cama_f22.count() + cama_f23.count() + cama_f24.count() + cama_f25.count() + cama_f26.count() + cama_f27.count() + cama_f28.count() + cama_f29.count() + cama_f30.count() + cama_f31.count() + cama_f32.count() + cama_f33.count() + cama_f34.count() + cama_f35.count() + cama_f36.count())

    caserna_m_camas_livres = 36 - caserna_m_camas_ocupadas
    caserna_f_camas_livres = 36 - caserna_f_camas_ocupadas

    taxa_ocupacao_caserna_m = (caserna_m_camas_ocupadas / 36) * 100
    taxa_ocupacao_caserna_f = (caserna_f_camas_ocupadas / 36) * 100

    casernas_camas_ocupadas = caserna_m_ocupada + caserna_f_ocupada
    taxa_ocupacao_casernas = (casernas_camas_ocupadas / 72) * 100

    total_camas_ocupadas = caserna_m_camas_ocupadas + caserna_f_camas_ocupadas
    total_camas_livres = 72 - total_camas_ocupadas

    ocupacoes_exercito = CV19_CamasOcupacoes.objects.filter(
        Q(origem="Exército") & Q(data_hora_inicio__lte=data_convertida) & Q(data_hora_fim__gt=data_convertida)).count()

    ocupacoes_faerea = CV19_CamasOcupacoes.objects.filter(
        Q(origem="FAérea") & Q(data_hora_inicio__lte=data_convertida) & Q(data_hora_fim__gt=data_convertida)).count()

    ocupacoes_marinha = CV19_CamasOcupacoes.objects.filter(
        Q(origem="Marinha") & Q(data_hora_inicio__lte=data_convertida) & Q(data_hora_fim__gt=data_convertida)).count()

    ocupacoes_gnr = CV19_CamasOcupacoes.objects.filter(
        Q(origem="GNR") & Q(data_hora_inicio__lte=data_convertida) & Q(data_hora_fim__gt=data_convertida)).count()

    ocupacoes_psp = CV19_CamasOcupacoes.objects.filter(
        Q(origem="PSP") & Q(data_hora_inicio__lte=data_convertida) & Q(data_hora_fim__gt=data_convertida)).count()

    ocupacoes_gp = CV19_CamasOcupacoes.objects.filter(
        Q(origem="GP") & Q(data_hora_inicio__lte=data_convertida) & Q(data_hora_fim__gt=data_convertida)).count()

    ocupacoes_civil = CV19_CamasOcupacoes.objects.filter(
        Q(origem="Civil-SNS") & Q(data_hora_inicio__lte=data_convertida) & Q(data_hora_fim__gt=data_convertida)).count()

    idd_0_19 = CV19_CamasOcupacoes.objects.filter(
        Q(idade__gte="0") & Q(idade__lt="20") & Q(data_hora_inicio__lte=data_convertida) & Q(
            data_hora_fim__gt=data_convertida)).count()
    idd_20_29 = CV19_CamasOcupacoes.objects.filter(
        Q(idade__gte="20") & Q(idade__lt="30") & Q(data_hora_inicio__lte=data_convertida) & Q(
            data_hora_fim__gt=data_convertida)).count()
    idd_30_39 = CV19_CamasOcupacoes.objects.filter(
        Q(idade__gte="30") & Q(idade__lt="40") & Q(data_hora_inicio__lte=data_convertida) & Q(
            data_hora_fim__gt=data_convertida)).count()
    idd_40_49 = CV19_CamasOcupacoes.objects.filter(
        Q(idade__gte="40") & Q(idade__lt="50") & Q(data_hora_inicio__lte=data_convertida) & Q(
            data_hora_fim__gt=data_convertida)).count()
    idd_50_59 = CV19_CamasOcupacoes.objects.filter(
        Q(idade__gte="50") & Q(idade__lt="60") & Q(data_hora_inicio__lte=data_convertida) & Q(
            data_hora_fim__gt=data_convertida)).count()
    idd_60_100 = CV19_CamasOcupacoes.objects.filter(
        Q(idade__gte="60") & Q(idade__lt="100") & Q(data_hora_inicio__lte=data_convertida) & Q(
            data_hora_fim__gt=data_convertida)).count()

    fotos = CV19_Fotos.objects.all()
    tem_fotos = fotos.count() > 0

    context = {
        'data_next': data_next,
        'data_last': data_last,

        'fotos': fotos,
        'tem_fotos': tem_fotos,

        'idd_0_19': idd_0_19,
        'idd_20_29': idd_20_29,
        'idd_30_39': idd_30_39,
        'idd_40_49': idd_40_49,
        'idd_50_59': idd_50_59,
        'idd_60_100': idd_60_100,

        'ocupacoes_exercito': ocupacoes_exercito,
        'ocupacoes_faerea': ocupacoes_faerea,
        'ocupacoes_marinha': ocupacoes_marinha,
        'ocupacoes_gnr': ocupacoes_gnr,
        'ocupacoes_psp': ocupacoes_psp,
        'ocupacoes_gp': ocupacoes_gp,
        'ocupacoes_civil': ocupacoes_civil,

        'recursos_empenhados_hoje': recursos_empenhados_hoje,

        'casernas_camas_ocupadas': casernas_camas_ocupadas,
        'taxa_ocupacao_casernas': taxa_ocupacao_casernas,

        'total_camas_ocupadas': total_camas_ocupadas,
        'total_camas_livres': total_camas_livres,

        'data_convertida': data_convertida,

        'situacao_efetivo': situacao_efetivo,
        'reforcos': reforcos,
        'cedencias': cedencias,
        'situacao_condutores': situacao_condutores,
        'existencias': existencias,
        'recursos_empenhados': recursos_empenhados,
        'servico_casernas': servico_casernas,
        'material_classe_viii': material_classe_viii,
        'empenhamentos': empenhamentos,
        'poc': poc,
        'servico_cam': servico_cam,

        'cama_m1': cama_m1,
        'cama_m1_ocupada': cama_m1_ocupada,
        'cama_m2': cama_m2,
        'cama_m2_ocupada': cama_m2_ocupada,
        'cama_m3': cama_m3,
        'cama_m3_ocupada': cama_m3_ocupada,
        'cama_m4': cama_m4,
        'cama_m4_ocupada': cama_m4_ocupada,
        'cama_m5': cama_m5,
        'cama_m5_ocupada': cama_m5_ocupada,
        'cama_m6': cama_m6,
        'cama_m6_ocupada': cama_m6_ocupada,
        'cama_m7_ocupada': cama_m7_ocupada,
        'cama_m7': cama_m7,
        'cama_m8_ocupada': cama_m8_ocupada,
        'cama_m8': cama_m8,
        'cama_m9_ocupada': cama_m9_ocupada,
        'cama_m9': cama_m9,
        'cama_m10_ocupada': cama_m10_ocupada,
        'cama_m10': cama_m10,
        'cama_m11_ocupada': cama_m11_ocupada,
        'cama_m11': cama_m11,
        'cama_m12_ocupada': cama_m12_ocupada,
        'cama_m12': cama_m12,
        'cama_m13_ocupada': cama_m13_ocupada,
        'cama_m13': cama_m13,
        'cama_m14_ocupada': cama_m14_ocupada,
        'cama_m14': cama_m14,
        'cama_m15_ocupada': cama_m15_ocupada,
        'cama_m15': cama_m15,
        'cama_m16_ocupada': cama_m16_ocupada,
        'cama_m16': cama_m16,
        'cama_m17_ocupada': cama_m17_ocupada,
        'cama_m17': cama_m17,
        'cama_m18_ocupada': cama_m18_ocupada,
        'cama_m18': cama_m18,
        'cama_m19_ocupada': cama_m19_ocupada,
        'cama_m19': cama_m19,
        'cama_m20_ocupada': cama_m20_ocupada,
        'cama_m20': cama_m20,
        'cama_m21_ocupada': cama_m21_ocupada,
        'cama_m21': cama_m21,
        'cama_m22_ocupada': cama_m22_ocupada,
        'cama_m22': cama_m22,
        'cama_m23_ocupada': cama_m23_ocupada,
        'cama_m23': cama_m23,
        'cama_m24_ocupada': cama_m24_ocupada,
        'cama_m24': cama_m24,
        'cama_m25_ocupada': cama_m25_ocupada,
        'cama_m25': cama_m26,
        'cama_m26_ocupada': cama_m26_ocupada,
        'cama_m26': cama_m26,
        'cama_m27_ocupada': cama_m27_ocupada,
        'cama_m27': cama_m27,
        'cama_m28_ocupada': cama_m28_ocupada,
        'cama_m28': cama_m28,
        'cama_m29_ocupada': cama_m29_ocupada,
        'cama_m29': cama_m29,
        'cama_m30_ocupada': cama_m30_ocupada,
        'cama_m30': cama_m30,
        'cama_m31_ocupada': cama_m31_ocupada,
        'cama_m31': cama_m31,
        'cama_m32_ocupada': cama_m32_ocupada,
        'cama_m32': cama_m32,
        'cama_m33_ocupada': cama_m33_ocupada,
        'cama_m33': cama_m33,
        'cama_m34_ocupada': cama_m34_ocupada,
        'cama_m34': cama_m34,
        'cama_m35_ocupada': cama_m35_ocupada,
        'cama_m35': cama_m35,
        'cama_m36_ocupada': cama_m36_ocupada,
        'cama_m36': cama_m36,

        'cama_f1': cama_f1,
        'cama_f1_ocupada': cama_f1_ocupada,
        'cama_f2': cama_f2,
        'cama_f2_ocupada': cama_f2_ocupada,
        'cama_f3': cama_f3,
        'cama_f3_ocupada': cama_f3_ocupada,
        'cama_f4': cama_f4,
        'cama_f4_ocupada': cama_f4_ocupada,
        'cama_f5': cama_f5,
        'cama_f5_ocupada': cama_f5_ocupada,
        'cama_f6': cama_f6,
        'cama_f6_ocupada': cama_f6_ocupada,
        'cama_f7_ocupada': cama_f7_ocupada,
        'cama_f7': cama_f7,
        'cama_f8_ocupada': cama_f8_ocupada,
        'cama_f8': cama_f8,
        'cama_f9_ocupada': cama_f9_ocupada,
        'cama_f9': cama_f9,
        'cama_f10_ocupada': cama_f10_ocupada,
        'cama_f10': cama_f10,
        'cama_f11_ocupada': cama_f11_ocupada,
        'cama_f11': cama_f11,
        'cama_f12_ocupada': cama_f12_ocupada,
        'cama_f12': cama_f12,
        'cama_f13_ocupada': cama_f13_ocupada,
        'cama_f13': cama_f13,
        'cama_f14_ocupada': cama_f14_ocupada,
        'cama_f14': cama_f14,
        'cama_f15_ocupada': cama_f15_ocupada,
        'cama_f15': cama_f15,
        'cama_f16_ocupada': cama_f16_ocupada,
        'cama_f16': cama_f16,
        'cama_f17_ocupada': cama_f17_ocupada,
        'cama_f17': cama_f17,
        'cama_f18_ocupada': cama_f18_ocupada,
        'cama_f18': cama_f18,
        'cama_f19_ocupada': cama_f19_ocupada,
        'cama_f19': cama_f19,
        'cama_f20_ocupada': cama_f20_ocupada,
        'cama_f20': cama_f20,
        'cama_f21_ocupada': cama_f21_ocupada,
        'cama_f21': cama_f21,
        'cama_f22_ocupada': cama_f22_ocupada,
        'cama_f22': cama_f22,
        'cama_f23_ocupada': cama_f23_ocupada,
        'cama_f23': cama_f23,
        'cama_f24_ocupada': cama_f24_ocupada,
        'cama_f24': cama_f24,
        'cama_f25_ocupada': cama_f25_ocupada,
        'cama_f25': cama_f26,
        'cama_f26_ocupada': cama_f26_ocupada,
        'cama_f26': cama_f26,
        'cama_f27_ocupada': cama_f27_ocupada,
        'cama_f27': cama_f27,
        'cama_f28_ocupada': cama_f28_ocupada,
        'cama_f28': cama_f28,
        'cama_f29_ocupada': cama_f29_ocupada,
        'cama_f29': cama_f29,
        'cama_f30_ocupada': cama_f30_ocupada,
        'cama_f30': cama_f30,
        'cama_f31_ocupada': cama_f31_ocupada,
        'cama_f31': cama_f31,
        'cama_f32_ocupada': cama_f32_ocupada,
        'cama_f32': cama_f32,
        'cama_f33_ocupada': cama_f33_ocupada,
        'cama_f33': cama_f33,
        'cama_f34_ocupada': cama_f34_ocupada,
        'cama_f34': cama_f34,
        'cama_f35_ocupada': cama_f35_ocupada,
        'cama_f35': cama_f35,
        'cama_f36_ocupada': cama_f36_ocupada,
        'cama_f36': cama_f36,

        'caserna_m_camas_ocupadas': caserna_m_camas_ocupadas,
        'caserna_f_camas_ocupadas': caserna_f_camas_ocupadas,

        'caserna_m_camas_livres': caserna_m_camas_livres,
        'caserna_f_camas_livres': caserna_f_camas_livres,

        'taxa_ocupacao_caserna_m': taxa_ocupacao_caserna_m,
        'taxa_ocupacao_caserna_f': taxa_ocupacao_caserna_f,

        'quarto_qm1_ocupado': quarto_qm1_ocupado,
        'quarto_qm2_ocupado': quarto_qm2_ocupado,
        'quarto_qm3_ocupado': quarto_qm3_ocupado,
        'quarto_qm4_ocupado': quarto_qm4_ocupado,
        'quarto_qm5_ocupado': quarto_qm5_ocupado,
        'quarto_qm6_ocupado': quarto_qm6_ocupado,

        'quarto_qf1_ocupado': quarto_qf1_ocupado,
        'quarto_qf2_ocupado': quarto_qf2_ocupado,
        'quarto_qf3_ocupado': quarto_qf3_ocupado,
        'quarto_qf4_ocupado': quarto_qf4_ocupado,
        'quarto_qf5_ocupado': quarto_qf5_ocupado,
        'quarto_qf6_ocupado': quarto_qf6_ocupado,

        'caserna_m_ocupada': caserna_m_ocupada,
        'caserna_f_ocupada': caserna_f_ocupada,

        'total_nr_racao_combate': total_nr_racao_combate,
        'total_nr_tendas': total_nr_tendas,
        'total_nr_burros_mato': total_nr_burros_mato,
        'total_nr_camas': total_nr_camas,
        'total_nr_sacos_cama': total_nr_sacos_cama,
        'total_nr_mat_cl_8': total_nr_mat_cl_8,
        'total_nr_viaturas': total_nr_viaturas,
        'feriados_anuais': feriados_anuais,

    }

    return render(request, 'infoboard/covid19/visualizacao/portal_externo.html', context)


# VISUALIZAÇÃO - PORTAL INTERNO

@login_required(login_url="/login/")
@user_passes_test(admin_covid19_visualizacao, login_url='/acesso_negado/')
def cv19_visualizacao(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    data_next = data_convertida + timedelta(days=1)
    data_last = data_convertida - timedelta(days=1)

    total_nr_racao_combate = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_racao_combate'))['nr_racao_combate__sum']

    total_nr_tendas = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_tendas'))['nr_tendas__sum']

    total_nr_burros_mato = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_burros_mato'))['nr_burros_mato__sum']

    total_nr_camas = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_camas'))['nr_camas__sum']

    total_nr_sacos_cama = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_sacos_cama'))['nr_sacos_cama__sum']

    total_nr_mat_cl_8 = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_mat_cl_8'))['nr_mat_cl_8__sum']

    total_nr_viaturas = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_viaturas'))['nr_viaturas__sum']

    situacao_efetivo = CV19_SituacaoEfetivos.objects.filter(
        Q(data_hora__day=data_convertida.day) & Q(data_hora__month=data_convertida.month) & Q(
            data_hora__year=data_convertida.year))

    reforcos = CV19_Reforcos.objects.filter(
        Q(data_hora__day=data_convertida.day) & Q(data_hora__month=data_convertida.month) & Q(
            data_hora__year=data_convertida.year))

    cedencias = CV19_Cedencias.objects.filter(
        Q(data_hora__day=data_convertida.day) & Q(data_hora__month=data_convertida.month) & Q(
            data_hora__year=data_convertida.year))

    situacao_condutores = CV19_SituacaoCondutores.objects.filter(
        Q(data_hora__day=data_convertida.day) & Q(data_hora__month=data_convertida.month) & Q(
            data_hora__year=data_convertida.year))

    existencias = CV19_Existencias.objects.filter(
        Q(data_hora__day=data_convertida.day) & Q(data_hora__month=data_convertida.month) & Q(
            data_hora__year=data_convertida.year))

    servico_casernas = CV19_ServicoCasernas.objects.filter(
        Q(data_hora__day=data_convertida.day) & Q(data_hora__month=data_convertida.month) & Q(
            data_hora__year=data_convertida.year))

    recursos_empenhados = CV19_RecursosEmpenhados.objects.filter(
        ~Q(data_hora__date=data_convertida.date())
    ).order_by('data_hora')

    recursos_empenhados_hoje = CV19_RecursosEmpenhados.objects.filter(
        Q(data_hora__date=data_convertida.date())
    ).order_by('data_hora')

    material_classe_viii = CV19_MaterialClasseVIII.objects.filter(
        Q(data_hora__day=data_convertida.day) & Q(data_hora__month=data_convertida.month) & Q(
            data_hora__year=data_convertida.year))

    empenhamentos = CV19_Empenhamentos.objects.all().order_by('data_hora')

    poc = CV19_POC.objects.filter(
        Q(data_hora__day=data_convertida.day) & Q(data_hora__month=data_convertida.month) & Q(
            data_hora__year=data_convertida.year))

    servico_cam = CV19_ServicoCAM.objects.filter(
        Q(data_hora__day=data_convertida.day) & Q(data_hora__month=data_convertida.month) & Q(
            data_hora__year=data_convertida.year))

    cama_m1 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=1) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m1_ocupada = cama_m1.count() > 0

    cama_m2 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=2) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m2_ocupada = cama_m2.count() > 0

    cama_m3 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=3) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m3_ocupada = cama_m3.count() > 0

    cama_m4 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=4) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m4_ocupada = cama_m4.count() > 0

    cama_m5 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=5) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m5_ocupada = cama_m5.count() > 0

    cama_m6 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=6) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m6_ocupada = cama_m6.count() > 0

    cama_m7 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=7) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m7_ocupada = cama_m7.count() > 0

    cama_m8 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=8) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m8_ocupada = cama_m8.count() > 0

    cama_m9 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=9) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m9_ocupada = cama_m9.count() > 0

    cama_m10 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=10) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m10_ocupada = cama_m10.count() > 0

    cama_m11 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=11) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m11_ocupada = cama_m11.count() > 0

    cama_m12 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=12) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m12_ocupada = cama_m12.count() > 0

    cama_m13 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=13) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m13_ocupada = cama_m13.count() > 0

    cama_m14 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=14) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m14_ocupada = cama_m14.count() > 0

    cama_m15 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=15) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m15_ocupada = cama_m15.count() > 0

    cama_m16 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=16) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m16_ocupada = cama_m16.count() > 0

    cama_m17 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=17) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m17_ocupada = cama_m17.count() > 0

    cama_m18 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=18) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m18_ocupada = cama_m18.count() > 0

    cama_m19 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=19) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m19_ocupada = cama_m19.count() > 0

    cama_m20 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=20) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m20_ocupada = cama_m20.count() > 0

    cama_m21 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=21) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m21_ocupada = cama_m21.count() > 0

    cama_m22 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=22) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m22_ocupada = cama_m22.count() > 0

    cama_m23 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=23) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m23_ocupada = cama_m23.count() > 0

    cama_m24 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=24) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m24_ocupada = cama_m24.count() > 0

    cama_m25 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=25) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m25_ocupada = cama_m25.count() > 0

    cama_m26 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=26) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m26_ocupada = cama_m26.count() > 0

    cama_m27 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=27) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m27_ocupada = cama_m27.count() > 0

    cama_m28 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=28) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m28_ocupada = cama_m28.count() > 0

    cama_m29 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=29) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m29_ocupada = cama_m29.count() > 0

    cama_m30 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=30) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m30_ocupada = cama_m30.count() > 0

    cama_m31 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=31) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m31_ocupada = cama_m31.count() > 0

    cama_m32 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=32) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m32_ocupada = cama_m32.count() > 0

    cama_m33 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=33) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m33_ocupada = cama_m33.count() > 0

    cama_m34 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=34) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m34_ocupada = cama_m34.count() > 0

    cama_m35 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=35) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m35_ocupada = cama_m35.count() > 0

    cama_m36 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="M") &
        Q(cama__nr_cama=36) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_m36_ocupada = cama_m36.count() > 0

    cama_f1 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=1) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f1_ocupada = cama_f1.count() > 0

    cama_f2 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=2) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f2_ocupada = cama_f2.count() > 0

    cama_f3 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=3) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f3_ocupada = cama_f3.count() > 0

    cama_f4 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=4) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f4_ocupada = cama_f4.count() > 0

    cama_f5 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=5) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f5_ocupada = cama_f5.count() > 0

    cama_f6 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=6) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f6_ocupada = cama_f6.count() > 0

    cama_f7 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=7) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f7_ocupada = cama_f7.count() > 0

    cama_f8 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=8) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f8_ocupada = cama_f8.count() > 0

    cama_f9 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=9) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f9_ocupada = cama_f9.count() > 0

    cama_f10 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=10) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f10_ocupada = cama_f10.count() > 0

    cama_f11 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=11) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f11_ocupada = cama_f11.count() > 0

    cama_f12 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=12) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f12_ocupada = cama_f12.count() > 0

    cama_f13 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=13) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f13_ocupada = cama_f13.count() > 0

    cama_f14 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=14) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f14_ocupada = cama_f14.count() > 0

    cama_f15 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=15) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f15_ocupada = cama_f15.count() > 0

    cama_f16 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=16) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f16_ocupada = cama_f16.count() > 0

    cama_f17 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=17) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f17_ocupada = cama_f17.count() > 0

    cama_f18 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=18) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f18_ocupada = cama_f18.count() > 0

    cama_f19 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=19) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f19_ocupada = cama_f19.count() > 0

    cama_f20 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=20) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f20_ocupada = cama_f20.count() > 0

    cama_f21 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=21) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f21_ocupada = cama_f21.count() > 0

    cama_f22 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=22) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f22_ocupada = cama_f22.count() > 0

    cama_f23 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=23) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f23_ocupada = cama_f23.count() > 0

    cama_f24 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=24) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f24_ocupada = cama_f24.count() > 0

    cama_f25 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=25) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f25_ocupada = cama_f25.count() > 0

    cama_f26 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=26) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f26_ocupada = cama_f26.count() > 0

    cama_f27 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=27) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f27_ocupada = cama_f27.count() > 0

    cama_f28 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=28) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f28_ocupada = cama_f28.count() > 0

    cama_f29 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=29) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f29_ocupada = cama_f29.count() > 0

    cama_f30 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=30) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f30_ocupada = cama_f30.count() > 0

    cama_f31 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=31) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f31_ocupada = cama_f31.count() > 0

    cama_f32 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=32) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f32_ocupada = cama_f32.count() > 0

    cama_f33 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=33) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f33_ocupada = cama_f33.count() > 0

    cama_f34 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=34) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f34_ocupada = cama_f34.count() > 0

    cama_f35 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=35) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f35_ocupada = cama_f35.count() > 0

    cama_f36 = CV19_CamasOcupacoes.objects.filter(
        Q(cama__caserna="F") &
        Q(cama__nr_cama=36) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida)
    )

    cama_f36_ocupada = cama_f36.count() > 0

    quarto_qm1_ocupado = cama_m1_ocupada or cama_m2_ocupada or cama_m3_ocupada or cama_m4_ocupada or cama_m5_ocupada or cama_m6_ocupada
    quarto_qm2_ocupado = cama_m7_ocupada or cama_m8_ocupada or cama_m9_ocupada or cama_m10_ocupada or cama_m11_ocupada or cama_m12_ocupada
    quarto_qm3_ocupado = cama_m13_ocupada or cama_m14_ocupada or cama_m15_ocupada or cama_m16_ocupada or cama_m17_ocupada or cama_m18_ocupada
    quarto_qm4_ocupado = cama_m19_ocupada or cama_m20_ocupada or cama_m21_ocupada or cama_m22_ocupada or cama_m23_ocupada or cama_m24_ocupada
    quarto_qm5_ocupado = cama_m25_ocupada or cama_m26_ocupada or cama_m27_ocupada or cama_m28_ocupada or cama_m29_ocupada or cama_m30_ocupada
    quarto_qm6_ocupado = cama_m31_ocupada or cama_m32_ocupada or cama_m33_ocupada or cama_m34_ocupada or cama_m35_ocupada or cama_m36_ocupada

    quarto_qf1_ocupado = cama_f1_ocupada or cama_f2_ocupada or cama_f3_ocupada or cama_f4_ocupada or cama_f5_ocupada or cama_f6_ocupada
    quarto_qf2_ocupado = cama_f7_ocupada or cama_f8_ocupada or cama_f9_ocupada or cama_f10_ocupada or cama_f11_ocupada or cama_f12_ocupada
    quarto_qf3_ocupado = cama_f13_ocupada or cama_f14_ocupada or cama_f15_ocupada or cama_f16_ocupada or cama_f17_ocupada or cama_f18_ocupada
    quarto_qf4_ocupado = cama_f19_ocupada or cama_f20_ocupada or cama_f21_ocupada or cama_f22_ocupada or cama_f23_ocupada or cama_f24_ocupada
    quarto_qf5_ocupado = cama_f25_ocupada or cama_f26_ocupada or cama_f27_ocupada or cama_f28_ocupada or cama_f29_ocupada or cama_f30_ocupada
    quarto_qf6_ocupado = cama_f31_ocupada or cama_f32_ocupada or cama_f33_ocupada or cama_f34_ocupada or cama_f35_ocupada or cama_f36_ocupada

    caserna_m_ocupada = quarto_qm1_ocupado or quarto_qm2_ocupado or quarto_qm3_ocupado or quarto_qm4_ocupado or quarto_qm5_ocupado or quarto_qm6_ocupado
    caserna_f_ocupada = quarto_qf1_ocupado or quarto_qf2_ocupado or quarto_qf3_ocupado or quarto_qf4_ocupado or quarto_qf5_ocupado or quarto_qf6_ocupado

    caserna_m_camas_ocupadas = (
            cama_m1.count() + cama_m2.count() + cama_m3.count() + cama_m4.count() + cama_m5.count() + cama_m6.count() + cama_m7.count() + cama_m8.count() + cama_m9.count() + cama_m10.count() + cama_m11.count() + cama_m12.count() + cama_m13.count() + cama_m14.count() + cama_m15.count() + cama_m16.count() + cama_m17.count() + cama_m18.count() + cama_m19.count() + cama_m20.count() + cama_m21.count() + cama_m22.count() + cama_m23.count() + cama_m24.count() + cama_m25.count() + cama_m26.count() + cama_m27.count() + cama_m28.count() + cama_m29.count() + cama_m30.count() + cama_m31.count() + cama_m32.count() + cama_m33.count() + cama_m34.count() + cama_m35.count() + cama_m36.count())
    caserna_f_camas_ocupadas = (
            cama_f1.count() + cama_f2.count() + cama_f3.count() + cama_f4.count() + cama_f5.count() + cama_f6.count() + cama_f7.count() + cama_f8.count() + cama_f9.count() + cama_f10.count() + cama_f11.count() + cama_f12.count() + cama_f13.count() + cama_f14.count() + cama_f15.count() + cama_f16.count() + cama_f17.count() + cama_f18.count() + cama_f19.count() + cama_f20.count() + cama_f21.count() + cama_f22.count() + cama_f23.count() + cama_f24.count() + cama_f25.count() + cama_f26.count() + cama_f27.count() + cama_f28.count() + cama_f29.count() + cama_f30.count() + cama_f31.count() + cama_f32.count() + cama_f33.count() + cama_f34.count() + cama_f35.count() + cama_f36.count())

    caserna_m_camas_livres = 36 - caserna_m_camas_ocupadas
    caserna_f_camas_livres = 36 - caserna_f_camas_ocupadas

    taxa_ocupacao_caserna_m = (caserna_m_camas_ocupadas / 36) * 100
    taxa_ocupacao_caserna_f = (caserna_f_camas_ocupadas / 36) * 100

    casernas_camas_ocupadas = caserna_m_ocupada + caserna_f_ocupada
    taxa_ocupacao_casernas = (casernas_camas_ocupadas / 72) * 100

    total_camas_ocupadas = caserna_m_camas_ocupadas + caserna_f_camas_ocupadas
    total_camas_livres = 72 - total_camas_ocupadas

    ocupacoes_exercito = CV19_CamasOcupacoes.objects.filter(
        Q(origem="Exército") & Q(data_hora_inicio__lte=data_convertida) & Q(data_hora_fim__gt=data_convertida)).count()

    ocupacoes_faerea = CV19_CamasOcupacoes.objects.filter(
        Q(origem="FAérea") & Q(data_hora_inicio__lte=data_convertida) & Q(data_hora_fim__gt=data_convertida)).count()

    ocupacoes_marinha = CV19_CamasOcupacoes.objects.filter(
        Q(origem="Marinha") & Q(data_hora_inicio__lte=data_convertida) & Q(data_hora_fim__gt=data_convertida)).count()

    ocupacoes_gnr = CV19_CamasOcupacoes.objects.filter(
        Q(origem="GNR") & Q(data_hora_inicio__lte=data_convertida) & Q(data_hora_fim__gt=data_convertida)).count()

    ocupacoes_psp = CV19_CamasOcupacoes.objects.filter(
        Q(origem="PSP") & Q(data_hora_inicio__lte=data_convertida) & Q(data_hora_fim__gt=data_convertida)).count()

    ocupacoes_gp = CV19_CamasOcupacoes.objects.filter(
        Q(origem="GP") & Q(data_hora_inicio__lte=data_convertida) & Q(data_hora_fim__gt=data_convertida)).count()

    ocupacoes_civil = CV19_CamasOcupacoes.objects.filter(
        Q(origem="Civil-SNS") & Q(data_hora_inicio__lte=data_convertida) & Q(data_hora_fim__gt=data_convertida)).count()

    idd_0_19 = CV19_CamasOcupacoes.objects.filter(
        Q(idade__gte="0") & Q(idade__lt="20") & Q(data_hora_inicio__lte=data_convertida) & Q(
            data_hora_fim__gt=data_convertida)).count()
    idd_20_29 = CV19_CamasOcupacoes.objects.filter(
        Q(idade__gte="20") & Q(idade__lt="30") & Q(data_hora_inicio__lte=data_convertida) & Q(
            data_hora_fim__gt=data_convertida)).count()
    idd_30_39 = CV19_CamasOcupacoes.objects.filter(
        Q(idade__gte="30") & Q(idade__lt="40") & Q(data_hora_inicio__lte=data_convertida) & Q(
            data_hora_fim__gt=data_convertida)).count()
    idd_40_49 = CV19_CamasOcupacoes.objects.filter(
        Q(idade__gte="40") & Q(idade__lt="50") & Q(data_hora_inicio__lte=data_convertida) & Q(
            data_hora_fim__gt=data_convertida)).count()
    idd_50_59 = CV19_CamasOcupacoes.objects.filter(
        Q(idade__gte="50") & Q(idade__lt="60") & Q(data_hora_inicio__lte=data_convertida) & Q(
            data_hora_fim__gt=data_convertida)).count()
    idd_60_100 = CV19_CamasOcupacoes.objects.filter(
        Q(idade__gte="60") & Q(idade__lt="100") & Q(data_hora_inicio__lte=data_convertida) & Q(
            data_hora_fim__gt=data_convertida)).count()

    fotos = CV19_Fotos.objects.all()
    tem_fotos = fotos.count() > 0

    context = {
        'data_next': data_next,
        'data_last': data_last,

        'fotos': fotos,
        'tem_fotos': tem_fotos,

        'idd_0_19': idd_0_19,
        'idd_20_29': idd_20_29,
        'idd_30_39': idd_30_39,
        'idd_40_49': idd_40_49,
        'idd_50_59': idd_50_59,
        'idd_60_100': idd_60_100,

        'ocupacoes_exercito': ocupacoes_exercito,
        'ocupacoes_faerea': ocupacoes_faerea,
        'ocupacoes_marinha': ocupacoes_marinha,
        'ocupacoes_gnr': ocupacoes_gnr,
        'ocupacoes_psp': ocupacoes_psp,
        'ocupacoes_gp': ocupacoes_gp,
        'ocupacoes_civil': ocupacoes_civil,

        'recursos_empenhados_hoje': recursos_empenhados_hoje,

        'casernas_camas_ocupadas': casernas_camas_ocupadas,
        'taxa_ocupacao_casernas': taxa_ocupacao_casernas,

        'total_camas_ocupadas': total_camas_ocupadas,
        'total_camas_livres': total_camas_livres,

        'data_convertida': data_convertida,

        'situacao_efetivo': situacao_efetivo,
        'reforcos': reforcos,
        'cedencias': cedencias,
        'situacao_condutores': situacao_condutores,
        'existencias': existencias,
        'recursos_empenhados': recursos_empenhados,
        'servico_casernas': servico_casernas,
        'material_classe_viii': material_classe_viii,
        'empenhamentos': empenhamentos,
        'poc': poc,
        'servico_cam': servico_cam,

        'cama_m1': cama_m1,
        'cama_m1_ocupada': cama_m1_ocupada,
        'cama_m2': cama_m2,
        'cama_m2_ocupada': cama_m2_ocupada,
        'cama_m3': cama_m3,
        'cama_m3_ocupada': cama_m3_ocupada,
        'cama_m4': cama_m4,
        'cama_m4_ocupada': cama_m4_ocupada,
        'cama_m5': cama_m5,
        'cama_m5_ocupada': cama_m5_ocupada,
        'cama_m6': cama_m6,
        'cama_m6_ocupada': cama_m6_ocupada,
        'cama_m7_ocupada': cama_m7_ocupada,
        'cama_m7': cama_m7,
        'cama_m8_ocupada': cama_m8_ocupada,
        'cama_m8': cama_m8,
        'cama_m9_ocupada': cama_m9_ocupada,
        'cama_m9': cama_m9,
        'cama_m10_ocupada': cama_m10_ocupada,
        'cama_m10': cama_m10,
        'cama_m11_ocupada': cama_m11_ocupada,
        'cama_m11': cama_m11,
        'cama_m12_ocupada': cama_m12_ocupada,
        'cama_m12': cama_m12,
        'cama_m13_ocupada': cama_m13_ocupada,
        'cama_m13': cama_m13,
        'cama_m14_ocupada': cama_m14_ocupada,
        'cama_m14': cama_m14,
        'cama_m15_ocupada': cama_m15_ocupada,
        'cama_m15': cama_m15,
        'cama_m16_ocupada': cama_m16_ocupada,
        'cama_m16': cama_m16,
        'cama_m17_ocupada': cama_m17_ocupada,
        'cama_m17': cama_m17,
        'cama_m18_ocupada': cama_m18_ocupada,
        'cama_m18': cama_m18,
        'cama_m19_ocupada': cama_m19_ocupada,
        'cama_m19': cama_m19,
        'cama_m20_ocupada': cama_m20_ocupada,
        'cama_m20': cama_m20,
        'cama_m21_ocupada': cama_m21_ocupada,
        'cama_m21': cama_m21,
        'cama_m22_ocupada': cama_m22_ocupada,
        'cama_m22': cama_m22,
        'cama_m23_ocupada': cama_m23_ocupada,
        'cama_m23': cama_m23,
        'cama_m24_ocupada': cama_m24_ocupada,
        'cama_m24': cama_m24,
        'cama_m25_ocupada': cama_m25_ocupada,
        'cama_m25': cama_m26,
        'cama_m26_ocupada': cama_m26_ocupada,
        'cama_m26': cama_m26,
        'cama_m27_ocupada': cama_m27_ocupada,
        'cama_m27': cama_m27,
        'cama_m28_ocupada': cama_m28_ocupada,
        'cama_m28': cama_m28,
        'cama_m29_ocupada': cama_m29_ocupada,
        'cama_m29': cama_m29,
        'cama_m30_ocupada': cama_m30_ocupada,
        'cama_m30': cama_m30,
        'cama_m31_ocupada': cama_m31_ocupada,
        'cama_m31': cama_m31,
        'cama_m32_ocupada': cama_m32_ocupada,
        'cama_m32': cama_m32,
        'cama_m33_ocupada': cama_m33_ocupada,
        'cama_m33': cama_m33,
        'cama_m34_ocupada': cama_m34_ocupada,
        'cama_m34': cama_m34,
        'cama_m35_ocupada': cama_m35_ocupada,
        'cama_m35': cama_m35,
        'cama_m36_ocupada': cama_m36_ocupada,
        'cama_m36': cama_m36,

        'cama_f1': cama_f1,
        'cama_f1_ocupada': cama_f1_ocupada,
        'cama_f2': cama_f2,
        'cama_f2_ocupada': cama_f2_ocupada,
        'cama_f3': cama_f3,
        'cama_f3_ocupada': cama_f3_ocupada,
        'cama_f4': cama_f4,
        'cama_f4_ocupada': cama_f4_ocupada,
        'cama_f5': cama_f5,
        'cama_f5_ocupada': cama_f5_ocupada,
        'cama_f6': cama_f6,
        'cama_f6_ocupada': cama_f6_ocupada,
        'cama_f7_ocupada': cama_f7_ocupada,
        'cama_f7': cama_f7,
        'cama_f8_ocupada': cama_f8_ocupada,
        'cama_f8': cama_f8,
        'cama_f9_ocupada': cama_f9_ocupada,
        'cama_f9': cama_f9,
        'cama_f10_ocupada': cama_f10_ocupada,
        'cama_f10': cama_f10,
        'cama_f11_ocupada': cama_f11_ocupada,
        'cama_f11': cama_f11,
        'cama_f12_ocupada': cama_f12_ocupada,
        'cama_f12': cama_f12,
        'cama_f13_ocupada': cama_f13_ocupada,
        'cama_f13': cama_f13,
        'cama_f14_ocupada': cama_f14_ocupada,
        'cama_f14': cama_f14,
        'cama_f15_ocupada': cama_f15_ocupada,
        'cama_f15': cama_f15,
        'cama_f16_ocupada': cama_f16_ocupada,
        'cama_f16': cama_f16,
        'cama_f17_ocupada': cama_f17_ocupada,
        'cama_f17': cama_f17,
        'cama_f18_ocupada': cama_f18_ocupada,
        'cama_f18': cama_f18,
        'cama_f19_ocupada': cama_f19_ocupada,
        'cama_f19': cama_f19,
        'cama_f20_ocupada': cama_f20_ocupada,
        'cama_f20': cama_f20,
        'cama_f21_ocupada': cama_f21_ocupada,
        'cama_f21': cama_f21,
        'cama_f22_ocupada': cama_f22_ocupada,
        'cama_f22': cama_f22,
        'cama_f23_ocupada': cama_f23_ocupada,
        'cama_f23': cama_f23,
        'cama_f24_ocupada': cama_f24_ocupada,
        'cama_f24': cama_f24,
        'cama_f25_ocupada': cama_f25_ocupada,
        'cama_f25': cama_f26,
        'cama_f26_ocupada': cama_f26_ocupada,
        'cama_f26': cama_f26,
        'cama_f27_ocupada': cama_f27_ocupada,
        'cama_f27': cama_f27,
        'cama_f28_ocupada': cama_f28_ocupada,
        'cama_f28': cama_f28,
        'cama_f29_ocupada': cama_f29_ocupada,
        'cama_f29': cama_f29,
        'cama_f30_ocupada': cama_f30_ocupada,
        'cama_f30': cama_f30,
        'cama_f31_ocupada': cama_f31_ocupada,
        'cama_f31': cama_f31,
        'cama_f32_ocupada': cama_f32_ocupada,
        'cama_f32': cama_f32,
        'cama_f33_ocupada': cama_f33_ocupada,
        'cama_f33': cama_f33,
        'cama_f34_ocupada': cama_f34_ocupada,
        'cama_f34': cama_f34,
        'cama_f35_ocupada': cama_f35_ocupada,
        'cama_f35': cama_f35,
        'cama_f36_ocupada': cama_f36_ocupada,
        'cama_f36': cama_f36,

        'caserna_m_camas_ocupadas': caserna_m_camas_ocupadas,
        'caserna_f_camas_ocupadas': caserna_f_camas_ocupadas,

        'caserna_m_camas_livres': caserna_m_camas_livres,
        'caserna_f_camas_livres': caserna_f_camas_livres,

        'taxa_ocupacao_caserna_m': taxa_ocupacao_caserna_m,
        'taxa_ocupacao_caserna_f': taxa_ocupacao_caserna_f,

        'quarto_qm1_ocupado': quarto_qm1_ocupado,
        'quarto_qm2_ocupado': quarto_qm2_ocupado,
        'quarto_qm3_ocupado': quarto_qm3_ocupado,
        'quarto_qm4_ocupado': quarto_qm4_ocupado,
        'quarto_qm5_ocupado': quarto_qm5_ocupado,
        'quarto_qm6_ocupado': quarto_qm6_ocupado,

        'quarto_qf1_ocupado': quarto_qf1_ocupado,
        'quarto_qf2_ocupado': quarto_qf2_ocupado,
        'quarto_qf3_ocupado': quarto_qf3_ocupado,
        'quarto_qf4_ocupado': quarto_qf4_ocupado,
        'quarto_qf5_ocupado': quarto_qf5_ocupado,
        'quarto_qf6_ocupado': quarto_qf6_ocupado,

        'caserna_m_ocupada': caserna_m_ocupada,
        'caserna_f_ocupada': caserna_f_ocupada,

        'total_nr_racao_combate': total_nr_racao_combate,
        'total_nr_tendas': total_nr_tendas,
        'total_nr_burros_mato': total_nr_burros_mato,
        'total_nr_camas': total_nr_camas,
        'total_nr_sacos_cama': total_nr_sacos_cama,
        'total_nr_mat_cl_8': total_nr_mat_cl_8,
        'total_nr_viaturas': total_nr_viaturas,
        'feriados_anuais': feriados_anuais,

    }

    return render(request, 'infoboard/covid19/visualizacao/index.html', context)


# ADMIN

@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin(request):
    situacao_efetivos = CV19_SituacaoEfetivos.objects.filter(
        Q(data_hora__day=timezone.now().day) & Q(data_hora__month=timezone.now().month) & Q(
            data_hora__year=timezone.now().year))

    reforcos = CV19_Reforcos.objects.filter(
        Q(data_hora__day=timezone.now().day) & Q(data_hora__month=timezone.now().month) & Q(
            data_hora__year=timezone.now().year))

    cedencias = CV19_Cedencias.objects.filter(
        Q(data_hora__day=timezone.now().day) & Q(data_hora__month=timezone.now().month) & Q(
            data_hora__year=timezone.now().year))

    situacao_condutores = CV19_SituacaoCondutores.objects.filter(
        Q(data_hora__day=timezone.now().day) & Q(data_hora__month=timezone.now().month) & Q(
            data_hora__year=timezone.now().year))

    existencias = CV19_Existencias.objects.filter(
        Q(data_hora__day=timezone.now().day) & Q(data_hora__month=timezone.now().month) & Q(
            data_hora__year=timezone.now().year))

    servico_casernas = CV19_ServicoCasernas.objects.filter(
        Q(data_hora__day=timezone.now().day) & Q(data_hora__month=timezone.now().month) & Q(
            data_hora__year=timezone.now().year))

    material_classe_viii = CV19_MaterialClasseVIII.objects.filter(
        Q(data_hora__day=timezone.now().day) & Q(data_hora__month=timezone.now().month) & Q(
            data_hora__year=timezone.now().year))

    poc = CV19_POC.objects.filter(
        Q(data_hora__day=timezone.now().day) & Q(data_hora__month=timezone.now().month) & Q(
            data_hora__year=timezone.now().year))

    servico_cam = CV19_ServicoCAM.objects.filter(
        Q(data_hora__day=timezone.now().day) & Q(data_hora__month=timezone.now().month) & Q(
            data_hora__year=timezone.now().year))

    context = {
        'situacao_efetivos': situacao_efetivos,
        'reforcos': reforcos,
        'cedencias': cedencias,
        'situacao_condutores': situacao_condutores,
        'existencias': existencias,
        'servico_casernas': servico_casernas,
        'servico_cam': servico_cam,
        'material_classe_viii': material_classe_viii,
        'poc': poc,
    }

    return render(request, 'infoboard/covid19/administracao/inicio.html', context)


# CASERNAS

@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_ocupacoes(request):
    ocupacoes = CV19_CamasOcupacoes.objects.all()

    ocupacoes_filter = CV19_CamasOcupacoesFilter(request.GET, queryset=ocupacoes)

    context = {
        'ocupacoes': ocupacoes,
        'ocupacoes_filter': ocupacoes_filter,
    }

    return render(request, 'infoboard/covid19/administracao/ocupacoes/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_ocupacoes_imprimir(request):
    ocupacoes = CV19_CamasOcupacoes.objects.all()

    ocupacoes_filter = CV19_CamasOcupacoesFilter(request.GET, queryset=ocupacoes)

    context = {
        'ocupacoes': ocupacoes,
        'ocupacoes_filter': ocupacoes_filter,
    }

    return render(request, 'infoboard/covid19/administracao/ocupacoes/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_ocupacoes_exercito_adicionar(request):
    form = CV19_CamasOcupacoesExercitoForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada adicionada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_ocupacoes"))

    context = {
        'form': form,
    }

    return render(request, 'infoboard/covid19/administracao/ocupacoes/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_ocupacoes_exercito_editar(request, pk=None):
    ocupacoes = get_object_or_404(CV19_CamasOcupacoes, id=pk)

    form = CV19_CamasOcupacoesExercitoForm(request.POST or None, request.FILES or None, instance=ocupacoes)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada editada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_ocupacoes"))

    context = {
        'ocupacoes': ocupacoes,
        'form': form,

    }

    return render(request, 'infoboard/covid19/administracao/ocupacoes/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_ocupacoes_exercito_apagar(request, pk=None):
    ocupacoes = get_object_or_404(CV19_CamasOcupacoes, id=pk)

    if request.method == 'POST':
        ocupacoes.delete()
        messages.success(request, 'Entrada apagada com sucesso!')

        return HttpResponseRedirect(
            reverse("cv19_admin_ocupacoes"))
    else:
        context = {
            "ocupacoes": ocupacoes,
        }

    return render(request, 'infoboard/covid19/administracao/ocupacoes/apagar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_ocupacoes_faerea_adicionar(request):
    form = CV19_CamasOcupacoesFAereaForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada adicionada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_ocupacoes"))

    context = {
        'form': form,
    }

    return render(request, 'infoboard/covid19/administracao/ocupacoes/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_ocupacoes_faerea_editar(request, pk=None):
    ocupacoes = get_object_or_404(CV19_CamasOcupacoes, id=pk)

    form = CV19_CamasOcupacoesFAereaForm(request.POST or None, request.FILES or None, instance=ocupacoes)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada editada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_ocupacoes"))

    context = {
        'ocupacoes': ocupacoes,
        'form': form,

    }

    return render(request, 'infoboard/covid19/administracao/ocupacoes/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_ocupacoes_faerea_apagar(request, pk=None):
    ocupacoes = get_object_or_404(CV19_CamasOcupacoes, id=pk)

    if request.method == 'POST':
        ocupacoes.delete()
        messages.success(request, 'Entrada apagada com sucesso!')

        return HttpResponseRedirect(
            reverse("cv19_admin_ocupacoes"))
    else:
        context = {
            "ocupacoes": ocupacoes,
        }

    return render(request, 'infoboard/covid19/administracao/ocupacoes/apagar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_ocupacoes_marinha_adicionar(request):
    form = CV19_CamasOcupacoesMarinhaForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada adicionada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_ocupacoes"))

    context = {
        'form': form,
    }

    return render(request, 'infoboard/covid19/administracao/ocupacoes/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_ocupacoes_marinha_editar(request, pk=None):
    ocupacoes = get_object_or_404(CV19_CamasOcupacoes, id=pk)

    form = CV19_CamasOcupacoesMarinhaForm(request.POST or None, request.FILES or None, instance=ocupacoes)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada editada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_ocupacoes"))

    context = {
        'ocupacoes': ocupacoes,
        'form': form,

    }

    return render(request, 'infoboard/covid19/administracao/ocupacoes/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_ocupacoes_marinha_apagar(request, pk=None):
    ocupacoes = get_object_or_404(CV19_CamasOcupacoes, id=pk)

    if request.method == 'POST':
        ocupacoes.delete()
        messages.success(request, 'Entrada apagada com sucesso!')

        return HttpResponseRedirect(
            reverse("cv19_admin_ocupacoes"))
    else:
        context = {
            "ocupacoes": ocupacoes,
        }

    return render(request, 'infoboard/covid19/administracao/ocupacoes/apagar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_ocupacoes_gnr_adicionar(request):
    form = CV19_CamasOcupacoesGNRForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada adicionada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_ocupacoes"))

    context = {
        'form': form,
    }

    return render(request, 'infoboard/covid19/administracao/ocupacoes/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_ocupacoes_gnr_editar(request, pk=None):
    ocupacoes = get_object_or_404(CV19_CamasOcupacoes, id=pk)

    form = CV19_CamasOcupacoesGNRForm(request.POST or None, request.FILES or None, instance=ocupacoes)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada editada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_ocupacoes"))

    context = {
        'ocupacoes': ocupacoes,
        'form': form,

    }

    return render(request, 'infoboard/covid19/administracao/ocupacoes/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_ocupacoes_gnr_apagar(request, pk=None):
    ocupacoes = get_object_or_404(CV19_CamasOcupacoes, id=pk)

    if request.method == 'POST':
        ocupacoes.delete()
        messages.success(request, 'Entrada apagada com sucesso!')

        return HttpResponseRedirect(
            reverse("cv19_admin_ocupacoes"))
    else:
        context = {
            "ocupacoes": ocupacoes,
        }

    return render(request, 'infoboard/covid19/administracao/ocupacoes/apagar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_ocupacoes_psp_adicionar(request):
    form = CV19_CamasOcupacoesPSPForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada adicionada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_ocupacoes"))

    context = {
        'form': form,
    }

    return render(request, 'infoboard/covid19/administracao/ocupacoes/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_ocupacoes_psp_editar(request, pk=None):
    ocupacoes = get_object_or_404(CV19_CamasOcupacoes, id=pk)

    form = CV19_CamasOcupacoesPSPForm(request.POST or None, request.FILES or None, instance=ocupacoes)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada editada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_ocupacoes"))

    context = {
        'ocupacoes': ocupacoes,
        'form': form,

    }

    return render(request, 'infoboard/covid19/administracao/ocupacoes/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_ocupacoes_psp_apagar(request, pk=None):
    ocupacoes = get_object_or_404(CV19_CamasOcupacoes, id=pk)

    if request.method == 'POST':
        ocupacoes.delete()
        messages.success(request, 'Entrada apagada com sucesso!')

        return HttpResponseRedirect(
            reverse("cv19_admin_ocupacoes"))
    else:
        context = {
            "ocupacoes": ocupacoes,
        }

    return render(request, 'infoboard/covid19/administracao/ocupacoes/apagar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_ocupacoes_gp_adicionar(request):
    form = CV19_CamasOcupacoesGPForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada adicionada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_ocupacoes"))

    context = {
        'form': form,
    }

    return render(request, 'infoboard/covid19/administracao/ocupacoes/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_ocupacoes_gp_editar(request, pk=None):
    ocupacoes = get_object_or_404(CV19_CamasOcupacoes, id=pk)

    form = CV19_CamasOcupacoesFAereaForm(request.POST or None, request.FILES or None, instance=ocupacoes)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada editada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_ocupacoes"))

    context = {
        'ocupacoes': ocupacoes,
        'form': form,

    }

    return render(request, 'infoboard/covid19/administracao/ocupacoes/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_ocupacoes_gp_apagar(request, pk=None):
    ocupacoes = get_object_or_404(CV19_CamasOcupacoes, id=pk)

    if request.method == 'POST':
        ocupacoes.delete()
        messages.success(request, 'Entrada apagada com sucesso!')

        return HttpResponseRedirect(
            reverse("cv19_admin_ocupacoes"))
    else:
        context = {
            "ocupacoes": ocupacoes,
        }

    return render(request, 'infoboard/covid19/administracao/ocupacoes/apagar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_ocupacoes_civil_adicionar(request):
    form = CV19_CamasOcupacoesCivilForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada adicionada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_ocupacoes"))

    context = {
        'form': form,
    }

    return render(request, 'infoboard/covid19/administracao/ocupacoes/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_ocupacoes_civil_editar(request, pk=None):
    ocupacoes = get_object_or_404(CV19_CamasOcupacoes, id=pk)

    form = CV19_CamasOcupacoesCivilForm(request.POST or None, request.FILES or None, instance=ocupacoes)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada editada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_ocupacoes"))

    context = {
        'ocupacoes': ocupacoes,
        'form': form,

    }

    return render(request, 'infoboard/covid19/administracao/ocupacoes/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_ocupacoes_civil_apagar(request, pk=None):
    ocupacoes = get_object_or_404(CV19_CamasOcupacoes, id=pk)

    if request.method == 'POST':
        ocupacoes.delete()
        messages.success(request, 'Entrada apagada com sucesso!')

        return HttpResponseRedirect(
            reverse("cv19_admin_ocupacoes"))
    else:
        context = {
            "ocupacoes": ocupacoes,
        }

    return render(request, 'infoboard/covid19/administracao/ocupacoes/apagar.html', context)


# SERVIÇOS CASERNAS

@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_servico_casernas(request):
    servico_casernas = CV19_ServicoCasernas.objects.all()

    context = {
        'servico_casernas': servico_casernas,
    }

    return render(request, 'infoboard/covid19/administracao/servico_casernas/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_servico_casernas_imprimir(request):
    servico_casernas = CV19_ServicoCasernas.objects.all()

    context = {
        'servico_casernas': servico_casernas,
    }

    return render(request, 'infoboard/covid19/administracao/servico_casernas/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_servico_casernas_adicionar(request):
    form = CV19_ServicoCasernasForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada adicionada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_servico_casernas"))

    context = {
        'form': form,
    }

    return render(request, 'infoboard/covid19/administracao/servico_casernas/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_servico_casernas_editar(request, pk=None):
    servico_casernas = get_object_or_404(CV19_ServicoCasernas, id=pk)

    form = CV19_ServicoCasernasForm(request.POST or None, request.FILES or None, instance=servico_casernas)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada editada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_servico_casernas"))

    context = {
        'servico_casernas': servico_casernas,
        'form': form,

    }

    return render(request, 'infoboard/covid19/administracao/servico_casernas/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_servico_casernas_apagar(request, pk=None):
    servico_casernas = get_object_or_404(CV19_ServicoCasernas, id=pk)

    if request.method == 'POST':
        servico_casernas.delete()
        messages.success(request, 'Entrada apagada com sucesso!')

        return HttpResponseRedirect(
            reverse("cv19_admin_servico_casernas"))
    else:
        context = {
            "servico_casernas": servico_casernas,
        }

    return render(request, 'infoboard/covid19/administracao/servico_casernas/apagar.html', context)


# SITUAÇÃO DE EFETIVOS

@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_situacao_efetivos(request):
    situacao_efetivos = CV19_SituacaoEfetivos.objects.all().order_by('data_hora')

    context = {
        'situacao_efetivos': situacao_efetivos,
    }

    return render(request, 'infoboard/covid19/administracao/situacao_efetivos/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_situacao_efetivos_imprimir(request):
    situacao_efetivos = CV19_SituacaoEfetivos.objects.all().order_by('data_hora')

    context = {
        'situacao_efetivos': situacao_efetivos,
    }

    return render(request, 'infoboard/covid19/administracao/situacao_efetivos/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_situacao_efetivos_adicionar(request):
    last = CV19_SituacaoEfetivos.objects.order_by('-data_hora').first()

    form = CV19_SituacaoEfetivosForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada adicionada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_situacao_efetivos"))

    context = {
        'last': last,
        'form': form,
    }

    return render(request, 'infoboard/covid19/administracao/situacao_efetivos/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_situacao_efetivos_editar(request, pk=None):
    situacao_efetivos = get_object_or_404(CV19_SituacaoEfetivos, id=pk)

    form = CV19_SituacaoEfetivosForm(request.POST or None, request.FILES or None, instance=situacao_efetivos)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada editada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_situacao_efetivos"))

    context = {
        'situacao_efetivos': situacao_efetivos,
        'form': form,

    }

    return render(request, 'infoboard/covid19/administracao/situacao_efetivos/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_situacao_efetivos_apagar(request, pk=None):
    situacao_efetivos = get_object_or_404(CV19_SituacaoEfetivos, id=pk)

    if request.method == 'POST':
        situacao_efetivos.delete()
        messages.success(request, 'Entrada apagada com sucesso!')

        return HttpResponseRedirect(
            reverse("cv19_admin_situacao_efetivos"))
    else:
        context = {
            "situacao_efetivos": situacao_efetivos,
        }

    return render(request, 'infoboard/covid19/administracao/situacao_efetivos/apagar.html', context)


# REFORÇOS

@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_reforcos(request):
    reforcos = CV19_Reforcos.objects.all().order_by('data_hora')

    context = {
        'reforcos': reforcos,
    }

    return render(request, 'infoboard/covid19/administracao/reforcos/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_reforcos_imprimir(request):
    reforcos = CV19_Reforcos.objects.all().order_by('data_hora')

    context = {
        'reforcos': reforcos,
    }

    return render(request, 'infoboard/covid19/administracao/reforcos/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_reforcos_adicionar(request):
    last = CV19_Reforcos.objects.order_by('-data_hora').first()

    form = CV19_ReforcosForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada adicionada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_reforcos"))

    context = {
        'form': form,
        'last': last,
    }

    return render(request, 'infoboard/covid19/administracao/reforcos/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_reforcos_editar(request, pk=None):
    reforcos = get_object_or_404(CV19_Reforcos, id=pk)

    form = CV19_ReforcosForm(request.POST or None, request.FILES or None, instance=reforcos)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada editada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_reforcos"))

    context = {
        'reforcos': reforcos,
        'form': form,

    }

    return render(request, 'infoboard/covid19/administracao/reforcos/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_reforcos_apagar(request, pk=None):
    reforcos = get_object_or_404(CV19_Reforcos, id=pk)

    if request.method == 'POST':
        reforcos.delete()
        messages.success(request, 'Entrada apagada com sucesso!')

        return HttpResponseRedirect(
            reverse("cv19_admin_reforcos"))
    else:
        context = {
            "reforcos": reforcos,
        }

    return render(request, 'infoboard/covid19/administracao/reforcos/apagar.html', context)


# CEDÊNCIAS

@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_cedencias(request):
    cedencias = CV19_Cedencias.objects.all().order_by('data_hora')

    context = {
        'cedencias': cedencias,
    }

    return render(request, 'infoboard/covid19/administracao/cedencias/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_cedencias_imprimir(request):
    cedencias = CV19_Cedencias.objects.all().order_by('data_hora')

    context = {
        'cedencias': cedencias,
    }

    return render(request, 'infoboard/covid19/administracao/cedencias/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_cedencias_adicionar(request):
    last = CV19_Cedencias.objects.order_by('-data_hora').first()

    form = CV19_CedenciasForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada adicionada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_cedencias"))

    context = {
        'form': form,
        'last': last,
    }

    return render(request, 'infoboard/covid19/administracao/cedencias/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_cedencias_editar(request, pk=None):
    cedencias = get_object_or_404(CV19_Cedencias, id=pk)

    form = CV19_CedenciasForm(request.POST or None, request.FILES or None, instance=cedencias)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada editada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_cedencias"))

    context = {
        'cedencias': cedencias,
        'form': form,

    }

    return render(request, 'infoboard/covid19/administracao/cedencias/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_cedencias_apagar(request, pk=None):
    cedencias = get_object_or_404(CV19_Cedencias, id=pk)

    if request.method == 'POST':
        cedencias.delete()
        messages.success(request, 'Entrada apagada com sucesso!')

        return HttpResponseRedirect(
            reverse("cv19_admin_cedencias"))
    else:
        context = {
            "cedencias": cedencias,
        }

    return render(request, 'infoboard/covid19/administracao/cedencias/apagar.html', context)


# SITUAÇÃO DE CONDUTORES

@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_situacao_condutores(request):
    situacao_condutores = CV19_SituacaoCondutores.objects.all().order_by('data_hora')

    context = {
        'situacao_condutores': situacao_condutores,
    }

    return render(request, 'infoboard/covid19/administracao/situacao_condutores/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_situacao_condutores_imprimir(request):
    situacao_condutores = CV19_SituacaoCondutores.objects.all().order_by('data_hora')

    context = {
        'situacao_condutores': situacao_condutores,
    }

    return render(request, 'infoboard/covid19/administracao/situacao_condutores/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_situacao_condutores_adicionar(request):
    form = CV19_SituacaoCondutoresForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada adicionada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_situacao_condutores"))

    context = {
        'form': form,
    }

    return render(request, 'infoboard/covid19/administracao/situacao_condutores/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_situacao_condutores_editar(request, pk=None):
    situacao_condutores = get_object_or_404(CV19_SituacaoCondutores, id=pk)

    form = CV19_SituacaoCondutoresForm(request.POST or None, request.FILES or None, instance=situacao_condutores)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada editada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_situacao_condutores"))

    context = {
        'situacao_condutores': situacao_condutores,
        'form': form,

    }

    return render(request, 'infoboard/covid19/administracao/situacao_condutores/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_situacao_condutores_apagar(request, pk=None):
    situacao_condutores = get_object_or_404(CV19_SituacaoCondutores, id=pk)

    if request.method == 'POST':
        situacao_condutores.delete()
        messages.success(request, 'Entrada apagada com sucesso!')

        return HttpResponseRedirect(
            reverse("cv19_admin_situacao_condutores"))
    else:
        context = {
            "situacao_condutores": situacao_condutores,
        }

    return render(request, 'infoboard/covid19/administracao/situacao_condutores/apagar.html', context)


# EXISTENCIAS

@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_existencias(request):
    existencias = CV19_Existencias.objects.all().order_by('data_hora')

    context = {
        'existencias': existencias,
    }

    return render(request, 'infoboard/covid19/administracao/existencias/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_existencias_imprimir(request):
    existencias = CV19_Existencias.objects.all().order_by('data_hora')

    context = {
        'existencias': existencias,
    }

    return render(request, 'infoboard/covid19/administracao/existencias/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_existencias_adicionar(request):
    last = CV19_Existencias.objects.order_by('-data_hora').first()

    form = CV19_ExistenciasForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada adicionada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_existencias"))

    context = {
        'form': form,
        'last': last,
    }

    return render(request, 'infoboard/covid19/administracao/existencias/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_existencias_editar(request, pk=None):
    existencias = get_object_or_404(CV19_Existencias, id=pk)

    form = CV19_ExistenciasForm(request.POST or None, request.FILES or None, instance=existencias)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada editada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_existencias"))

    context = {
        'existencias': existencias,
        'form': form,

    }

    return render(request, 'infoboard/covid19/administracao/existencias/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_existencias_apagar(request, pk=None):
    existencias = get_object_or_404(CV19_Existencias, id=pk)

    if request.method == 'POST':
        existencias.delete()
        messages.success(request, 'Entrada apagada com sucesso!')

        return HttpResponseRedirect(
            reverse("cv19_admin_existencias"))
    else:
        context = {
            "existencias": existencias,
        }

    return render(request, 'infoboard/covid19/administracao/existencias/apagar.html', context)


# RECURSOS EMPENHADOS

@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_recursos_empenhados(request):
    recursos_empenhados = CV19_RecursosEmpenhados.objects.all().order_by('data_hora')

    total_nr_racao_combate = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_racao_combate'))['nr_racao_combate__sum']

    total_nr_tendas = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_tendas'))['nr_tendas__sum']

    total_nr_burros_mato = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_burros_mato'))['nr_burros_mato__sum']

    total_nr_camas = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_camas'))['nr_camas__sum']

    total_nr_sacos_cama = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_sacos_cama'))['nr_sacos_cama__sum']

    total_nr_mat_cl_8 = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_mat_cl_8'))['nr_mat_cl_8__sum']

    total_nr_viaturas = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_viaturas'))['nr_viaturas__sum']

    context = {
        'recursos_empenhados': recursos_empenhados,

        'total_nr_racao_combate': total_nr_racao_combate,
        'total_nr_tendas': total_nr_tendas,
        'total_nr_burros_mato': total_nr_burros_mato,
        'total_nr_camas': total_nr_camas,
        'total_nr_sacos_cama': total_nr_sacos_cama,
        'total_nr_mat_cl_8': total_nr_mat_cl_8,
        'total_nr_viaturas': total_nr_viaturas,
    }

    return render(request, 'infoboard/covid19/administracao/recursos_empenhados/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_recursos_empenhados_imprimir(request):
    recursos_empenhados = CV19_RecursosEmpenhados.objects.all().order_by('data_hora')

    total_nr_racao_combate = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_racao_combate'))['nr_racao_combate__sum']

    total_nr_tendas = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_tendas'))['nr_tendas__sum']

    total_nr_burros_mato = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_burros_mato'))['nr_burros_mato__sum']

    total_nr_camas = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_camas'))['nr_camas__sum']

    total_nr_sacos_cama = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_sacos_cama'))['nr_sacos_cama__sum']

    total_nr_mat_cl_8 = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_mat_cl_8'))['nr_mat_cl_8__sum']

    total_nr_viaturas = CV19_RecursosEmpenhados.objects.aggregate(Sum('nr_viaturas'))['nr_viaturas__sum']

    context = {
        'recursos_empenhados': recursos_empenhados,

        'total_nr_racao_combate': total_nr_racao_combate,
        'total_nr_tendas': total_nr_tendas,
        'total_nr_burros_mato': total_nr_burros_mato,
        'total_nr_camas': total_nr_camas,
        'total_nr_sacos_cama': total_nr_sacos_cama,
        'total_nr_mat_cl_8': total_nr_mat_cl_8,
        'total_nr_viaturas': total_nr_viaturas,
    }

    return render(request, 'infoboard/covid19/administracao/recursos_empenhados/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_recursos_empenhados_adicionar(request):
    form = CV19_RecursosEmpenhadosForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada adicionada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_recursos_empenhados"))

    context = {
        'form': form,
    }

    return render(request, 'infoboard/covid19/administracao/recursos_empenhados/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_recursos_empenhados_editar(request, pk=None):
    recursos_empenhados = get_object_or_404(CV19_RecursosEmpenhados, id=pk)

    form = CV19_RecursosEmpenhadosForm(request.POST or None, request.FILES or None, instance=recursos_empenhados)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada editada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_recursos_empenhados"))

    context = {
        'recursos_empenhados': recursos_empenhados,
        'form': form,

    }

    return render(request, 'infoboard/covid19/administracao/recursos_empenhados/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_recursos_empenhados_apagar(request, pk=None):
    recursos_empenhados = get_object_or_404(CV19_RecursosEmpenhados, id=pk)

    if request.method == 'POST':
        recursos_empenhados.delete()
        messages.success(request, 'Entrada apagada com sucesso!')

        return HttpResponseRedirect(
            reverse("cv19_admin_recursos_empenhados"))
    else:
        context = {
            "recursos_empenhados": recursos_empenhados,
        }

    return render(request, 'infoboard/covid19/administracao/recursos_empenhados/apagar.html', context)


# MATERIAL CLASSE VIII

@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_material_classe_viii(request):
    material_classe_viii = CV19_MaterialClasseVIII.objects.all().order_by('data_hora')

    context = {
        'material_classe_viii': material_classe_viii,
    }

    return render(request, 'infoboard/covid19/administracao/material_classe_viii/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_material_classe_viii_imprimir(request):
    material_classe_viii = CV19_MaterialClasseVIII.objects.all().order_by('data_hora')

    context = {
        'material_classe_viii': material_classe_viii,
    }

    return render(request, 'infoboard/covid19/administracao/material_classe_viii/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_material_classe_viii_adicionar(request):
    last = CV19_MaterialClasseVIII.objects.order_by('-data_hora').first()

    form = CV19_MaterialClasseVIIIForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada adicionada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_material_classe_viii"))

    context = {
        'form': form,
        'last': last,
    }

    return render(request, 'infoboard/covid19/administracao/material_classe_viii/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_material_classe_viii_editar(request, pk=None):
    material_classe_viii = get_object_or_404(CV19_MaterialClasseVIII, id=pk)

    form = CV19_MaterialClasseVIIIForm(request.POST or None, request.FILES or None, instance=material_classe_viii)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada editada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_material_classe_viii"))

    context = {
        'material_classe_viii': material_classe_viii,
        'form': form,

    }

    return render(request, 'infoboard/covid19/administracao/material_classe_viii/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_material_classe_viii_apagar(request, pk=None):
    material_classe_viii = get_object_or_404(CV19_MaterialClasseVIII, id=pk)

    if request.method == 'POST':
        material_classe_viii.delete()
        messages.success(request, 'Entrada apagada com sucesso!')

        return HttpResponseRedirect(
            reverse("cv19_admin_material_classe_viii"))
    else:
        context = {
            "material_classe_viii": material_classe_viii,
        }

    return render(request, 'infoboard/covid19/administracao/material_classe_viii/apagar.html', context)


# EMPENHAMENTOS

@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_empenhamentos(request):
    empenhamentos = CV19_Empenhamentos.objects.all().order_by('data_hora')

    context = {
        'empenhamentos': empenhamentos,
    }

    return render(request, 'infoboard/covid19/administracao/empenhamentos/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_empenhamentos_imprimir(request):
    empenhamentos = CV19_Empenhamentos.objects.all().order_by('data_hora')

    context = {
        'empenhamentos': empenhamentos,
    }

    return render(request, 'infoboard/covid19/administracao/empenhamentos/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_empenhamentos_adicionar(request):
    form = CV19_EmpenhamentosForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada adicionada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_empenhamentos"))

    context = {
        'form': form,
    }

    return render(request, 'infoboard/covid19/administracao/empenhamentos/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_empenhamentos_editar(request, pk=None):
    empenhamentos = get_object_or_404(CV19_Empenhamentos, id=pk)

    form = CV19_EmpenhamentosForm(request.POST or None, request.FILES or None, instance=empenhamentos)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada editada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_empenhamentos"))

    context = {
        'empenhamentos': empenhamentos,
        'form': form,

    }

    return render(request, 'infoboard/covid19/administracao/empenhamentos/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_empenhamentos_apagar(request, pk=None):
    empenhamentos = get_object_or_404(CV19_Empenhamentos, id=pk)

    if request.method == 'POST':
        empenhamentos.delete()
        messages.success(request, 'Entrada apagada com sucesso!')

        return HttpResponseRedirect(
            reverse("cv19_admin_empenhamentos"))
    else:
        context = {
            "empenhamentos": empenhamentos,
        }

    return render(request, 'infoboard/covid19/administracao/empenhamentos/apagar.html', context)


# POC

@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_poc(request):
    poc = CV19_POC.objects.all().order_by('data_hora')

    context = {
        'poc': poc,
    }

    return render(request, 'infoboard/covid19/administracao/poc/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_poc_imprimir(request):
    poc = CV19_POC.objects.all().order_by('data_hora')

    context = {
        'poc': poc,
    }

    return render(request, 'infoboard/covid19/administracao/poc/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_poc_adicionar(request):
    last = CV19_POC.objects.order_by('-data_hora').first()

    form = CV19_POCForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada adicionada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_poc"))

    context = {
        'last': last,
        'form': form,
    }

    return render(request, 'infoboard/covid19/administracao/poc/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_poc_editar(request, pk=None):
    poc = get_object_or_404(CV19_POC, id=pk)

    form = CV19_POCForm(request.POST or None, request.FILES or None, instance=poc)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada editada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_poc"))

    context = {
        'poc': poc,
        'form': form,

    }

    return render(request, 'infoboard/covid19/administracao/poc/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_poc_apagar(request, pk=None):
    poc = get_object_or_404(CV19_POC, id=pk)

    if request.method == 'POST':
        poc.delete()
        messages.success(request, 'Entrada apagada com sucesso!')

        return HttpResponseRedirect(
            reverse("cv19_admin_poc"))
    else:
        context = {
            "poc": poc,
        }

    return render(request, 'infoboard/covid19/administracao/poc/apagar.html', context)


# SERVIÇO CAM

@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_servico_cam(request):
    servico_cam = CV19_ServicoCAM.objects.all().order_by('data_hora')

    context = {
        'servico_cam': servico_cam,
    }

    return render(request, 'infoboard/covid19/administracao/servico_cam/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_servico_cam_imprimir(request):
    servico_cam = CV19_ServicoCAM.objects.all().order_by('data_hora')

    context = {
        'servico_cam': servico_cam,
    }

    return render(request, 'infoboard/covid19/administracao/servico_cam/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_servico_cam_adicionar(request):
    last = CV19_ServicoCAM.objects.order_by('-data_hora').first()

    form = CV19_ServicoCAMForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada adicionada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_servico_cam"))

    context = {
        'last': last,
        'form': form,
    }

    return render(request, 'infoboard/covid19/administracao/servico_cam/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_servico_cam_editar(request, pk=None):
    servico_cam = get_object_or_404(CV19_ServicoCAM, id=pk)

    form = CV19_ServicoCAMForm(request.POST or None, request.FILES or None, instance=servico_cam)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada editada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_admin_servico_cam"))

    context = {
        'servico_cam': servico_cam,
        'form': form,

    }

    return render(request, 'infoboard/covid19/administracao/servico_cam/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_servico_cam_apagar(request, pk=None):
    servico_cam = get_object_or_404(CV19_ServicoCAM, id=pk)

    if request.method == 'POST':
        servico_cam.delete()
        messages.success(request, 'Entrada apagada com sucesso!')

        return HttpResponseRedirect(
            reverse("cv19_admin_servico_cam"))
    else:
        context = {
            "servico_cam": servico_cam,
        }

    return render(request, 'infoboard/covid19/administracao/servico_cam/apagar.html', context)


# FOTOS

@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_fotos(request):
    fotos = CV19_Fotos.objects.all()

    tem_fotos = fotos.count() > 0

    form = CV19_FotosForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, "Foto adicionada com sucesso!")
        return HttpResponseRedirect(reverse('cv19_admin_fotos'))
    context = {
        "fotos": fotos,
        "tem_fotos": tem_fotos,
        "form": form,
    }
    return render(request, 'infoboard/covid19/administracao/fotos/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_escrita, login_url='/acesso_negado/')
def cv19_admin_fotos_apagar(request, pk):
    fotos = get_object_or_404(CV19_Fotos, id=pk)
    fotos_apagar = get_object_or_404(CV19_Fotos, id=pk).delete()

    context = {
        'fotos': fotos,
        'fotos_apagar': fotos_apagar,
    }
    return HttpResponseRedirect(reverse("cv19_admin_fotos"))


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_unidade_resumo, login_url='/acesso_negado/')
def cv19_resumo(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()
    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    nao_verificado = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(adicionado__gte=(hoje - timedelta(days=1))) &
        Q(verificacao_sois=True)).order_by('-adicionado')

    nr_nao_verificado = nao_verificado.count()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(verificacao_sois=True))

    nr_casos = casos.count()

    casos_confirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(caso="Confirmado") &
        Q(verificacao_sois=True))

    casos_confirmados_of = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(caso="Confirmado") &
        Q(verificacao_sois=True))

    casos_confirmados_sar = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(caso="Confirmado") &
        Q(verificacao_sois=True))

    casos_confirmados_pra = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(caso="Confirmado") &
        Q(verificacao_sois=True))

    casos_confirmados_civ = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(caso="Confirmado") &
        Q(verificacao_sois=True))

    contactos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Contacto") &
        Q(verificacao_sois=True))

    contactos_domicilio = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Contacto") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    contactos_unidade = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Contacto") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    contactos_domicilio_of = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Contacto") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    contactos_unidade_of = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Contacto") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    contactos_domicilio_sar = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Contacto") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    contactos_unidade_sar = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Contacto") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    contactos_domicilio_pra = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Contacto") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    contactos_unidade_pra = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Contacto") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    contactos_domicilio_civ = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Contacto") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    contactos_unidade_civ = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Contacto") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    nr_contactos = contactos.count()
    nr_contactos_domicilio = contactos_domicilio.count()
    nr_contactos_unidade = contactos_unidade.count()

    nr_contactos_domicilio_of = contactos_domicilio_of.count()
    nr_contactos_unidade_of = contactos_unidade_of.count()
    nr_contactos_of = nr_contactos_domicilio_of + nr_contactos_unidade_of

    nr_contactos_domicilio_sar = contactos_domicilio_sar.count()
    nr_contactos_unidade_sar = contactos_unidade_sar.count()
    nr_contactos_sar = nr_contactos_domicilio_sar + nr_contactos_unidade_sar

    nr_contactos_domicilio_pra = contactos_domicilio_pra.count()
    nr_contactos_unidade_pra = contactos_unidade_pra.count()
    nr_contactos_pra = nr_contactos_domicilio_pra + nr_contactos_unidade_pra

    nr_contactos_domicilio_civ = contactos_domicilio_civ.count()
    nr_contactos_unidade_civ = contactos_unidade_civ.count()
    nr_contactos_civ = nr_contactos_domicilio_civ + nr_contactos_unidade_civ

    suspeitos_validados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito Validado") &
        Q(verificacao_sois=True))

    suspeitos_validados_domicilio = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito Validado") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    suspeitos_validados_unidade = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito Validado") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    suspeitos_validados_domicilio_of = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito Validado") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    suspeitos_validados_unidade_of = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito Validado") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    suspeitos_validados_domicilio_sar = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito Validado") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    suspeitos_validados_unidade_sar = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito Validado") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    suspeitos_validados_domicilio_pra = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito Validado") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    suspeitos_validados_unidade_pra = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito Validado") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    suspeitos_validados_domicilio_civ = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito Validado") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    suspeitos_validados_unidade_civ = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito Validado") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    nr_suspeitos_validados = suspeitos_validados.count()
    nr_suspeitos_validados_domicilio = suspeitos_validados_domicilio.count()
    nr_suspeitos_validados_unidade = suspeitos_validados_unidade.count()

    nr_suspeitos_validados_domicilio_of = suspeitos_validados_domicilio_of.count()
    nr_suspeitos_validados_unidade_of = suspeitos_validados_unidade_of.count()
    nr_suspeitos_validados_of = nr_suspeitos_validados_domicilio_of + nr_suspeitos_validados_unidade_of

    nr_suspeitos_validados_domicilio_sar = suspeitos_validados_domicilio_sar.count()
    nr_suspeitos_validados_unidade_sar = suspeitos_validados_unidade_sar.count()
    nr_suspeitos_validados_sar = nr_suspeitos_validados_domicilio_sar + nr_suspeitos_validados_unidade_sar

    nr_suspeitos_validados_domicilio_pra = suspeitos_validados_domicilio_pra.count()
    nr_suspeitos_validados_unidade_pra = suspeitos_validados_unidade_pra.count()
    nr_suspeitos_validados_pra = nr_suspeitos_validados_domicilio_pra + nr_suspeitos_validados_unidade_pra

    nr_suspeitos_validados_domicilio_civ = suspeitos_validados_domicilio_civ.count()
    nr_suspeitos_validados_unidade_civ = suspeitos_validados_unidade_civ.count()
    nr_suspeitos_validados_civ = nr_suspeitos_validados_domicilio_civ + nr_suspeitos_validados_unidade_civ

    infirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Infirmado") &
        Q(verificacao_sois=True))

    infirmados_domicilio = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Infirmado") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    infirmados_unidade = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Infirmado") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    infirmados_domicilio_of = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Infirmado") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    infirmados_unidade_of = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Infirmado") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    infirmados_domicilio_sar = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Infirmado") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    infirmados_unidade_sar = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Infirmado") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    infirmados_domicilio_pra = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Infirmado") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    infirmados_unidade_pra = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Infirmado") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    infirmados_domicilio_civ = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Infirmado") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    infirmados_unidade_civ = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Infirmado") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    nr_infirmados = infirmados.count()
    nr_infirmados_domicilio = infirmados_domicilio.count()
    nr_infirmados_unidade = infirmados_unidade.count()

    nr_infirmados_domicilio_of = infirmados_domicilio_of.count()
    nr_infirmados_unidade_of = infirmados_unidade_of.count()
    nr_infirmados_of = nr_infirmados_domicilio_of + nr_infirmados_unidade_of

    nr_infirmados_domicilio_sar = infirmados_domicilio_sar.count()
    nr_infirmados_unidade_sar = infirmados_unidade_sar.count()
    nr_infirmados_sar = nr_infirmados_domicilio_sar + nr_infirmados_unidade_sar

    nr_infirmados_domicilio_pra = infirmados_domicilio_pra.count()
    nr_infirmados_unidade_pra = infirmados_unidade_pra.count()
    nr_infirmados_pra = nr_infirmados_domicilio_pra + nr_infirmados_unidade_pra

    nr_infirmados_domicilio_civ = infirmados_domicilio_civ.count()
    nr_infirmados_unidade_civ = infirmados_unidade_civ.count()
    nr_infirmados_civ = nr_infirmados_domicilio_civ + nr_infirmados_unidade_civ

    confirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Confirmado") &
        Q(verificacao_sois=True))

    confirmados_domicilio = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Confirmado") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    confirmados_unidade = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Confirmado") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    confirmados_domicilio_of = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Confirmado") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    confirmados_unidade_of = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Confirmado") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    confirmados_domicilio_sar = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Confirmado") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    confirmados_unidade_sar = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Confirmado") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    confirmados_domicilio_pra = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Confirmado") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    confirmados_unidade_pra = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Confirmado") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    confirmados_domicilio_civ = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Confirmado") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    confirmados_unidade_civ = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Confirmado") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    nr_confirmados = confirmados.count()
    nr_confirmados_domicilio = confirmados_domicilio.count()
    nr_confirmados_unidade = confirmados_unidade.count()

    nr_confirmados_domicilio_of = confirmados_domicilio_of.count()
    nr_confirmados_unidade_of = confirmados_unidade_of.count()
    nr_confirmados_of = nr_confirmados_domicilio_of + nr_confirmados_unidade_of

    nr_confirmados_domicilio_sar = confirmados_domicilio_sar.count()
    nr_confirmados_unidade_sar = confirmados_unidade_sar.count()
    nr_confirmados_sar = nr_confirmados_domicilio_sar + nr_confirmados_unidade_sar

    nr_confirmados_domicilio_pra = confirmados_domicilio_pra.count()
    nr_confirmados_unidade_pra = confirmados_unidade_pra.count()
    nr_confirmados_pra = nr_confirmados_domicilio_pra + nr_confirmados_unidade_pra

    nr_confirmados_domicilio_civ = confirmados_domicilio_civ.count()
    nr_confirmados_unidade_civ = confirmados_unidade_civ.count()
    nr_confirmados_civ = nr_confirmados_domicilio_civ + nr_confirmados_unidade_civ

    recuperados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado") &
        Q(verificacao_sois=True))

    recuperados_domicilio = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    recuperados_unidade = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    recuperados_of = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado") &
        Q(verificacao_sois=True))

    recuperados_domicilio_of = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    recuperados_unidade_of = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    recuperados_sar = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado") &
        Q(verificacao_sois=True))

    recuperados_domicilio_sar = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    recuperados_unidade_sar = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    recuperados_pra = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado") &
        Q(verificacao_sois=True))

    recuperados_domicilio_pra = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    recuperados_unidade_pra = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    recuperados_civ = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado") &
        Q(verificacao_sois=True))

    recuperados_domicilio_civ = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    recuperados_unidade_civ = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    nr_recuperados = recuperados.count()
    nr_recuperados_domicilio = recuperados_domicilio.count()
    nr_recuperados_unidade = recuperados_unidade.count()

    nr_recuperados_domicilio_of = recuperados_domicilio_of.count()
    nr_recuperados_unidade_of = recuperados_unidade_of.count()
    nr_recuperados_of = recuperados_of.count()

    nr_recuperados_domicilio_sar = recuperados_domicilio_sar.count()
    nr_recuperados_unidade_sar = recuperados_unidade_sar.count()
    nr_recuperados_sar = recuperados_sar.count()

    nr_recuperados_domicilio_pra = recuperados_domicilio_pra.count()
    nr_recuperados_unidade_pra = recuperados_unidade_pra.count()
    nr_recuperados_pra = recuperados_pra.count()

    nr_recuperados_domicilio_civ = recuperados_domicilio_civ.count()
    nr_recuperados_unidade_civ = recuperados_unidade_civ.count()
    nr_recuperados_civ = recuperados_civ.count()

    suspeitos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito") &
        Q(verificacao_sois=True))

    suspeitos_domicilio = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    suspeitos_unidade = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    suspeitos_domicilio_of = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    suspeitos_unidade_of = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    suspeitos_domicilio_sar = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    suspeitos_unidade_sar = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    suspeitos_domicilio_pra = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    suspeitos_unidade_pra = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    suspeitos_domicilio_civ = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito") &
        Q(caso_local="Domicílio") &
        Q(verificacao_sois=True))

    suspeitos_unidade_civ = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito") &
        Q(caso_local="Unidade") &
        Q(verificacao_sois=True))

    nr_suspeitos = suspeitos.count()
    nr_suspeitos_domicilio = suspeitos_domicilio.count()
    nr_suspeitos_unidade = suspeitos_unidade.count()

    nr_suspeitos_domicilio_of = suspeitos_domicilio_of.count()
    nr_suspeitos_unidade_of = suspeitos_unidade_of.count()
    nr_suspeitos_of = nr_suspeitos_domicilio_of + nr_suspeitos_unidade_of

    nr_suspeitos_domicilio_sar = suspeitos_domicilio_sar.count()
    nr_suspeitos_unidade_sar = suspeitos_unidade_sar.count()
    nr_suspeitos_sar = nr_suspeitos_domicilio_sar + nr_suspeitos_unidade_sar

    nr_suspeitos_domicilio_pra = suspeitos_domicilio_pra.count()
    nr_suspeitos_unidade_pra = suspeitos_unidade_pra.count()
    nr_suspeitos_pra = nr_suspeitos_domicilio_pra + nr_suspeitos_unidade_pra

    nr_suspeitos_domicilio_civ = suspeitos_domicilio_civ.count()
    nr_suspeitos_unidade_civ = suspeitos_unidade_civ.count()
    nr_suspeitos_civ = nr_suspeitos_domicilio_civ + nr_suspeitos_unidade_civ

    nr_casos_confirmados_of = nr_recuperados_of + nr_confirmados_of
    nr_casos_confirmados_sar = nr_recuperados_sar + nr_confirmados_sar
    nr_casos_confirmados_pra = nr_recuperados_pra + nr_confirmados_pra
    nr_casos_confirmados_civ = nr_recuperados_civ + nr_confirmados_civ
    nr_casos_confirmados = nr_casos_confirmados_of + nr_casos_confirmados_sar + nr_casos_confirmados_pra + nr_casos_confirmados_civ

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'pessoas_vinculadas': pessoas_vinculadas,
        'casos_filter': casos_filter,

        'nao_verificado': nao_verificado,
        'nr_nao_verificado': nr_nao_verificado,

        'casos': casos,
        'nr_casos': nr_casos,

        'casos_confirmados': casos_confirmados,
        'nr_casos_confirmados': nr_casos_confirmados,

        'casos_confirmados_of': casos_confirmados_of,
        'nr_casos_confirmados_of': nr_casos_confirmados_of,

        'casos_confirmados_sar': casos_confirmados_sar,
        'nr_casos_confirmados_sar': nr_casos_confirmados_sar,

        'casos_confirmados_pra': casos_confirmados_pra,
        'nr_casos_confirmados_pra': nr_casos_confirmados_pra,

        'casos_confirmados_civ': casos_confirmados_civ,
        'nr_casos_confirmados_civ': nr_casos_confirmados_civ,

        'contactos': contactos,
        'nr_contactos': nr_contactos,
        'nr_contactos_domicilio': nr_contactos_domicilio,
        'nr_contactos_unidade': nr_contactos_unidade,
        'nr_contactos_of': nr_contactos_of,
        'nr_contactos_domicilio_of': nr_contactos_domicilio_of,
        'nr_contactos_unidade_of': nr_contactos_unidade_of,
        'nr_contactos_sar': nr_contactos_sar,
        'nr_contactos_domicilio_sar': nr_contactos_domicilio_sar,
        'nr_contactos_unidade_sar': nr_contactos_unidade_sar,
        'nr_contactos_pra': nr_contactos_pra,
        'nr_contactos_domicilio_pra': nr_contactos_domicilio_pra,
        'nr_contactos_unidade_pra': nr_contactos_unidade_pra,
        'nr_contactos_civ': nr_contactos_civ,
        'nr_contactos_domicilio_civ': nr_contactos_domicilio_civ,
        'nr_contactos_unidade_civ': nr_contactos_unidade_civ,

        'suspeitos': suspeitos,
        'nr_suspeitos': nr_suspeitos,

        'nr_suspeitos_domicilio': nr_suspeitos_domicilio,
        'nr_suspeitos_unidade': nr_suspeitos_unidade,
        'nr_suspeitos_of': nr_suspeitos_of,
        'nr_suspeitos_domicilio_of': nr_suspeitos_domicilio_of,
        'nr_suspeitos_unidade_of': nr_suspeitos_unidade_of,
        'nr_suspeitos_sar': nr_suspeitos_sar,
        'nr_suspeitos_domicilio_sar': nr_suspeitos_domicilio_sar,
        'nr_suspeitos_unidade_sar': nr_suspeitos_unidade_sar,
        'nr_suspeitos_pra': nr_suspeitos_pra,
        'nr_suspeitos_domicilio_pra': nr_suspeitos_domicilio_pra,
        'nr_suspeitos_unidade_pra': nr_suspeitos_unidade_pra,
        'nr_suspeitos_civ': nr_suspeitos_civ,
        'nr_suspeitos_domicilio_civ': nr_suspeitos_domicilio_civ,
        'nr_suspeitos_unidade_civ': nr_suspeitos_unidade_civ,

        'suspeitos_validados': suspeitos_validados,
        'nr_suspeitos_validados': nr_suspeitos_validados,
        'nr_suspeitos_validados_domicilio': nr_suspeitos_validados_domicilio,
        'nr_suspeitos_validados_unidade': nr_suspeitos_validados_unidade,
        'nr_suspeitos_validados_of': nr_suspeitos_validados_of,
        'nr_suspeitos_validados_domicilio_of': nr_suspeitos_validados_domicilio_of,
        'nr_suspeitos_validados_unidade_of': nr_suspeitos_validados_unidade_of,
        'nr_suspeitos_validados_sar': nr_suspeitos_validados_sar,
        'nr_suspeitos_validados_domicilio_sar': nr_suspeitos_validados_domicilio_sar,
        'nr_suspeitos_validados_unidade_sar': nr_suspeitos_validados_unidade_sar,
        'nr_suspeitos_validados_pra': nr_suspeitos_validados_pra,
        'nr_suspeitos_validados_domicilio_pra': nr_suspeitos_validados_domicilio_pra,
        'nr_suspeitos_validados_unidade_pra': nr_suspeitos_validados_unidade_pra,
        'nr_suspeitos_validados_civ': nr_suspeitos_validados_civ,
        'nr_suspeitos_validados_domicilio_civ': nr_suspeitos_validados_domicilio_civ,
        'nr_suspeitos_validados_unidade_civ': nr_suspeitos_validados_unidade_civ,

        'infirmados': infirmados,
        'nr_infirmados': nr_infirmados,
        'nr_infirmados_domicilio': nr_infirmados_domicilio,
        'nr_infirmados_unidade': nr_infirmados_unidade,
        'nr_infirmados_of': nr_infirmados_of,
        'nr_infirmados_domicilio_of': nr_infirmados_domicilio_of,
        'nr_infirmados_unidade_of': nr_infirmados_unidade_of,
        'nr_infirmados_sar': nr_infirmados_sar,
        'nr_infirmados_domicilio_sar': nr_infirmados_domicilio_sar,
        'nr_infirmados_unidade_sar': nr_infirmados_unidade_sar,
        'nr_infirmados_pra': nr_infirmados_pra,
        'nr_infirmados_domicilio_pra': nr_infirmados_domicilio_pra,
        'nr_infirmados_unidade_pra': nr_infirmados_unidade_pra,
        'nr_infirmados_civ': nr_infirmados_civ,
        'nr_infirmados_domicilio_civ': nr_infirmados_domicilio_civ,
        'nr_infirmados_unidade_civ': nr_infirmados_unidade_civ,

        'confirmados': confirmados,
        'nr_confirmados': nr_confirmados,
        'nr_confirmados_domicilio': nr_confirmados_domicilio,
        'nr_confirmados_unidade': nr_confirmados_unidade,
        'nr_confirmados_of': nr_confirmados_of,
        'nr_confirmados_domicilio_of': nr_confirmados_domicilio_of,
        'nr_confirmados_unidade_of': nr_confirmados_unidade_of,
        'nr_confirmados_sar': nr_confirmados_sar,
        'confirmados_domicilio_sar': confirmados_domicilio_sar,
        'nr_confirmados_domicilio_sar': nr_confirmados_domicilio_sar,
        'confirmados_unidade_sar': confirmados_unidade_sar,
        'nr_confirmados_unidade_sar': nr_confirmados_unidade_sar,
        'nr_confirmados_pra': nr_confirmados_pra,
        'nr_confirmados_domicilio_pra': nr_confirmados_domicilio_pra,
        'nr_confirmados_unidade_pra': nr_confirmados_unidade_pra,
        'nr_confirmados_civ': nr_confirmados_civ,
        'nr_confirmados_domicilio_civ': nr_confirmados_domicilio_civ,
        'nr_confirmados_unidade_civ': nr_confirmados_unidade_civ,

        'recuperados': recuperados,
        'nr_recuperados': nr_recuperados,
        'nr_recuperados_domicilio': nr_recuperados_domicilio,
        'nr_recuperados_unidade': nr_recuperados_unidade,
        'recuperados_of': recuperados_of,
        'nr_recuperados_of': nr_recuperados_of,
        'nr_recuperados_domicilio_of': nr_recuperados_domicilio_of,
        'nr_recuperados_unidade_of': nr_recuperados_unidade_of,
        'recuperados_sar': recuperados_sar,
        'nr_recuperados_sar': nr_recuperados_sar,
        'nr_recuperados_domicilio_sar': nr_recuperados_domicilio_sar,
        'nr_recuperados_unidade_sar': nr_recuperados_unidade_sar,
        'recuperados_pra': recuperados_pra,
        'nr_recuperados_pra': nr_recuperados_pra,
        'nr_recuperados_domicilio_pra': nr_recuperados_domicilio_pra,
        'nr_recuperados_unidade_pra': nr_recuperados_unidade_pra,
        'recuperados_civ': recuperados_civ,
        'nr_recuperados_civ': nr_recuperados_civ,
        'nr_recuperados_domicilio_civ': nr_recuperados_domicilio_civ,
        'nr_recuperados_unidade_civ': nr_recuperados_unidade_civ,
    }
    return render(request, 'infoboard/covid19/unidade/resumo.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_unidade_casos, login_url='/acesso_negado/')
def cv19_casos(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()
    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    nao_verificado = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(verificacao_sois=False) | Q(verificacao_btm__isnull=True))).order_by('-adicionado')

    nr_nao_verificado = nao_verificado.count()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(verificacao_sois=True))

    contactos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Contacto") &
        Q(verificacao_sois=True))

    nr_contactos = contactos.count()

    suspeitos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito") &
        Q(verificacao_sois=True))

    nr_suspeitos = suspeitos.count()

    suspeitos_validados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito Validado") &
        Q(verificacao_sois=True))

    nr_suspeitos_validados = suspeitos_validados.count()

    infirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Infirmado") &
        Q(verificacao_sois=True))

    nr_infirmados = infirmados.count()

    confirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Confirmado") &
        Q(verificacao_sois=True))

    nr_confirmados = confirmados.count()

    recuperados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado") &
        Q(verificacao_sois=True))

    nr_recuperados = recuperados.count()

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,

        'nao_verificado': nao_verificado,
        'nr_nao_verificado': nr_nao_verificado,

        'nr_contactos': nr_contactos,
        'nr_suspeitos': nr_suspeitos,
        'nr_suspeitos_validados': nr_suspeitos_validados,
        'nr_infirmados': nr_infirmados,
        'nr_confirmados': nr_confirmados,
        'nr_recuperados': nr_recuperados,

        'contactos': contactos,
        'suspeitos': suspeitos,
        'suspeitos_validados': suspeitos_validados,
        'infirmados': infirmados,
        'recuperados': recuperados,
        'confirmados': confirmados,
    }
    return render(request, 'infoboard/covid19/unidade/casos/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_unidade_casos, login_url='/acesso_negado/')
def cv19_casos_global(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()
    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    nao_verificado = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(verificacao_sois=False) | Q(verificacao_btm__isnull=True))).order_by('-adicionado')

    nr_nao_verificado = nao_verificado.count()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(verificacao_sois=True)).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa',
                                           'data_inicio_caso')

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,

        'nao_verificado': nao_verificado,
        'nr_nao_verificado': nr_nao_verificado,

    }
    return render(request, 'infoboard/covid19/unidade/casos/lista_global.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_unidade_casos, login_url='/acesso_negado/')
def cv19_casos_global_imprimir(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()
    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    nao_verificado = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(verificacao_sois=False) | Q(verificacao_btm__isnull=True))).order_by('-adicionado')

    nr_nao_verificado = nao_verificado.count()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(verificacao_sois=True)).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa',
                                           'data_inicio_caso')

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,

        'nao_verificado': nao_verificado,
        'nr_nao_verificado': nr_nao_verificado,

    }
    return render(request, 'infoboard/covid19/unidade/casos/imprimir_global.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_unidade_casos, login_url='/acesso_negado/')
def cv19_casos_imprimir(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()

    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(verificacao_sois=True))

    nr_contactos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Contacto") &
        Q(verificacao_sois=True)).count()

    nr_suspeitos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito") &
        Q(verificacao_sois=True)).count()

    nr_suspeitos_validados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito Validado") &
        Q(verificacao_sois=True)).count()

    nr_infirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Infirmado") &
        Q(verificacao_sois=True)).count()

    nr_confirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Confirmado") &
        Q(verificacao_sois=True)).count()

    nr_recuperados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado") &
        Q(verificacao_sois=True)).count()

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,
        'nr_contactos': nr_contactos,
        'nr_suspeitos': nr_suspeitos,
        'nr_suspeitos_validados': nr_suspeitos_validados,
        'nr_infirmados': nr_infirmados,
        'nr_confirmados': nr_confirmados,
        'nr_recuperados': nr_recuperados,
    }
    return render(request, 'infoboard/covid19/unidade/casos/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_unidade_casos, login_url='/acesso_negado/')
def cv19_casos_adicionar(request, pk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Caso adicionado com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos"))

    context = {
        'form': form,
        'pessoa': pessoa,
    }
    return render(request, 'infoboard/covid19/unidade/casos/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_unidade_casos, login_url='/acesso_negado/')
def cv19_casos_individual(request, pk=None):
    pessoa = get_object_or_404(PessoaVinculada, id=pk)
    ultimo_relato = CV19_Casos.objects.filter(user_id=pk).latest('adicionado')
    casos = CV19_Casos.objects.filter(Q(user_id=pk)).order_by('-data_inicio_caso')
    context = {
        'casos': casos,
        'ultimo_relato': ultimo_relato,
        'pessoa': pessoa,
    }
    return render(request, 'infoboard/covid19/unidade/casos/lista_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_unidade_casos, login_url='/acesso_negado/')
def cv19_casos_individual_relatorio(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    relatorio = get_object_or_404(CV19_Casos, id=pkk)
    context = {
        'relatorio': relatorio,
    }
    return render(request, 'infoboard/covid19/unidade/casos/relatorio.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_unidade_casos, login_url='/acesso_negado/')
def cv19_casos_individual_adicionar(request, pk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Alteração ao caso adicionada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_individual", kwargs={'pk': pk}))

    context = {
        'form': form,
        'pessoa': pessoa,
    }
    return render(request, 'infoboard/covid19/unidade/casos/adicionar_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_unidade_casos, login_url='/acesso_negado/')
def cv19_casos_individual_editar(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    caso = get_object_or_404(CV19_Casos, id=pkk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, instance=caso)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Alteração ao caso editada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_individual", kwargs={'pk': pk}))

    context = {
        'form': form,
        'pessoa': pessoa,
        'caso': caso,
    }
    return render(request, 'infoboard/covid19/unidade/casos/editar_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_unidade_casos, login_url='/acesso_negado/')
def cv19_casos_individual_apagar(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    caso = get_object_or_404(CV19_Casos, id=pkk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, instance=caso)

    if request.method == 'POST':
        caso.delete()
        messages.success(request, 'Entrada apagada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos"))

    context = {
        'form': form,
        'pessoa': pessoa,
        'caso': caso,
    }
    return render(request, 'infoboard/covid19/unidade/casos/apagar_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_ccs_casos, login_url='/acesso_negado/')
def cv19_casos_ccs(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()
    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c))

    contactos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Contacto"))

    nr_contactos = contactos.count()

    suspeitos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito"))

    nr_suspeitos = suspeitos.count()

    suspeitos_validados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito Validado"))

    nr_suspeitos_validados = suspeitos_validados.count()

    infirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Infirmado"))

    nr_infirmados = infirmados.count()

    confirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Confirmado"))

    nr_confirmados = confirmados.count()

    recuperados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado"))

    nr_recuperados = recuperados.count()

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,

        'nr_contactos': nr_contactos,
        'nr_suspeitos': nr_suspeitos,
        'nr_suspeitos_validados': nr_suspeitos_validados,
        'nr_infirmados': nr_infirmados,
        'nr_confirmados': nr_confirmados,
        'nr_recuperados': nr_recuperados,

        'contactos': contactos,
        'suspeitos': suspeitos,
        'suspeitos_validados': suspeitos_validados,
        'infirmados': infirmados,
        'recuperados': recuperados,
        'confirmados': confirmados,
    }
    return render(request, 'infoboard/covid19/unidade/casos/ccs/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_ccs_casos, login_url='/acesso_negado/')
def cv19_casos_ccs_imprimir(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()

    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c))

    nr_contactos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Contacto")).count()

    nr_suspeitos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito")).count()

    nr_suspeitos_validados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito Validado")).count()

    nr_infirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Infirmado")).count()

    nr_confirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Confirmado")).count()

    nr_recuperados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado")).count()

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,
        'nr_contactos': nr_contactos,
        'nr_suspeitos': nr_suspeitos,
        'nr_suspeitos_validados': nr_suspeitos_validados,
        'nr_infirmados': nr_infirmados,
        'nr_confirmados': nr_confirmados,
        'nr_recuperados': nr_recuperados,
    }
    return render(request, 'infoboard/covid19/unidade/casos/ccs/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_ccs_casos, login_url='/acesso_negado/')
def cv19_casos_ccs_global(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()
    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    nao_verificado = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        (Q(verificacao_sois=False) | Q(verificacao_btm__isnull=True))).order_by('-adicionado')

    nr_nao_verificado = nao_verificado.count()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS")).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa',
                                           'data_inicio_caso')

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,

        'nao_verificado': nao_verificado,
        'nr_nao_verificado': nr_nao_verificado,

    }
    return render(request, 'infoboard/covid19/unidade/casos/ccs/lista_global.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_ccs_casos, login_url='/acesso_negado/')
def cv19_casos_ccs_global_imprimir(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()
    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    nao_verificado = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        (Q(verificacao_sois=False) | Q(verificacao_btm__isnull=True))).order_by('-adicionado')

    nr_nao_verificado = nao_verificado.count()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS")).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa',
                                           'data_inicio_caso')

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,

        'nao_verificado': nao_verificado,
        'nr_nao_verificado': nr_nao_verificado,

    }
    return render(request, 'infoboard/covid19/unidade/casos/ccs/imprimir_global.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_ccs_casos, login_url='/acesso_negado/')
def cv19_casos_ccs_adicionar(request, pk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Caso adicionado com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_ccs"))

    context = {
        'form': form,
        'pessoa': pessoa,
    }
    return render(request, 'infoboard/covid19/unidade/casos/ccs/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_ccs_casos, login_url='/acesso_negado/')
def cv19_casos_ccs_individual(request, pk=None):
    pessoa = get_object_or_404(PessoaVinculada, id=pk)
    ultimo_relato = CV19_Casos.objects.filter(user_id=pk).latest('adicionado')
    casos = CV19_Casos.objects.filter(Q(user_id=pk)).order_by('-data_inicio_caso')
    context = {
        'casos': casos,
        'ultimo_relato': ultimo_relato,
        'pessoa': pessoa,
    }
    return render(request, 'infoboard/covid19/unidade/casos/ccs/lista_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_ccs_casos, login_url='/acesso_negado/')
def cv19_casos_ccs_individual_relatorio(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    relatorio = get_object_or_404(CV19_Casos, id=pkk)
    context = {
        'relatorio': relatorio,
    }
    return render(request, 'infoboard/covid19/unidade/casos/ccs/relatorio.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_ccs_casos, login_url='/acesso_negado/')
def cv19_casos_ccs_individual_adicionar(request, pk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Alteração ao caso adicionada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_ccs_individual", kwargs={'pk': pk}))

    context = {
        'form': form,
        'pessoa': pessoa,
    }
    return render(request, 'infoboard/covid19/unidade/casos/ccs/adicionar_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_ccs_casos, login_url='/acesso_negado/')
def cv19_casos_ccs_individual_editar(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    caso = get_object_or_404(CV19_Casos, id=pkk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, instance=caso)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Alteração ao caso editada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_ccs_individual", kwargs={'pk': pk}))

    context = {
        'form': form,
        'pessoa': pessoa,
        'caso': caso,
    }
    return render(request, 'infoboard/covid19/unidade/casos/ccs/editar_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_ccs_casos, login_url='/acesso_negado/')
def cv19_casos_ccs_individual_apagar(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    caso = get_object_or_404(CV19_Casos, id=pkk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, instance=caso)

    if request.method == 'POST':
        caso.delete()
        messages.success(request, 'Entrada apagada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_ccs"))

    context = {
        'form': form,
        'pessoa': pessoa,
        'caso': caso,
    }
    return render(request, 'infoboard/covid19/unidade/casos/ccs/apagar_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_compge_casos, login_url='/acesso_negado/')
def cv19_casos_compge(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()
    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c))

    contactos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Contacto"))

    nr_contactos = contactos.count()

    suspeitos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito"))

    nr_suspeitos = suspeitos.count()

    suspeitos_validados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito Validado"))

    nr_suspeitos_validados = suspeitos_validados.count()

    infirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Infirmado"))

    nr_infirmados = infirmados.count()

    confirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Confirmado"))

    nr_confirmados = confirmados.count()

    recuperados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado"))

    nr_recuperados = recuperados.count()

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,

        'nr_contactos': nr_contactos,
        'nr_suspeitos': nr_suspeitos,
        'nr_suspeitos_validados': nr_suspeitos_validados,
        'nr_infirmados': nr_infirmados,
        'nr_confirmados': nr_confirmados,
        'nr_recuperados': nr_recuperados,

        'contactos': contactos,
        'suspeitos': suspeitos,
        'suspeitos_validados': suspeitos_validados,
        'infirmados': infirmados,
        'recuperados': recuperados,
        'confirmados': confirmados,
    }
    return render(request, 'infoboard/covid19/unidade/casos/compge/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_compge_casos, login_url='/acesso_negado/')
def cv19_casos_compge_imprimir(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()

    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c))

    nr_contactos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Contacto")).count()

    nr_suspeitos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito")).count()

    nr_suspeitos_validados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito Validado")).count()

    nr_infirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Infirmado")).count()

    nr_confirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Confirmado")).count()

    nr_recuperados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado")).count()

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,
        'nr_contactos': nr_contactos,
        'nr_suspeitos': nr_suspeitos,
        'nr_suspeitos_validados': nr_suspeitos_validados,
        'nr_infirmados': nr_infirmados,
        'nr_confirmados': nr_confirmados,
        'nr_recuperados': nr_recuperados,
    }
    return render(request, 'infoboard/covid19/unidade/casos/compge/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_compge_casos, login_url='/acesso_negado/')
def cv19_casos_compge_global(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()
    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    nao_verificado = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        (Q(verificacao_sois=False) | Q(verificacao_btm__isnull=True))).order_by('-adicionado')

    nr_nao_verificado = nao_verificado.count()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE")).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa',
                                           'data_inicio_caso')

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,

        'nao_verificado': nao_verificado,
        'nr_nao_verificado': nr_nao_verificado,

    }
    return render(request, 'infoboard/covid19/unidade/casos/compge/lista_global.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_compge_casos, login_url='/acesso_negado/')
def cv19_casos_compge_global_imprimir(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()
    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    nao_verificado = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        (Q(verificacao_sois=False) | Q(verificacao_btm__isnull=True))).order_by('-adicionado')

    nr_nao_verificado = nao_verificado.count()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE")).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa',
                                           'data_inicio_caso')

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,

        'nao_verificado': nao_verificado,
        'nr_nao_verificado': nr_nao_verificado,

    }
    return render(request, 'infoboard/covid19/unidade/casos/compge/imprimir_global.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_compge_casos, login_url='/acesso_negado/')
def cv19_casos_compge_adicionar(request, pk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Caso adicionado com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_compge"))

    context = {
        'form': form,
        'pessoa': pessoa,
    }
    return render(request, 'infoboard/covid19/unidade/casos/compge/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_compge_casos, login_url='/acesso_negado/')
def cv19_casos_compge_individual(request, pk=None):
    pessoa = get_object_or_404(PessoaVinculada, id=pk)
    ultimo_relato = CV19_Casos.objects.filter(user_id=pk).latest('adicionado')
    casos = CV19_Casos.objects.filter(Q(user_id=pk)).order_by('-data_inicio_caso')
    context = {
        'casos': casos,
        'ultimo_relato': ultimo_relato,
        'pessoa': pessoa,
    }
    return render(request, 'infoboard/covid19/unidade/casos/compge/lista_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_compge_casos, login_url='/acesso_negado/')
def cv19_casos_compge_individual_relatorio(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    relatorio = get_object_or_404(CV19_Casos, id=pkk)
    context = {
        'relatorio': relatorio,
    }
    return render(request, 'infoboard/covid19/unidade/casos/compge/relatorio.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_compge_casos, login_url='/acesso_negado/')
def cv19_casos_compge_individual_adicionar(request, pk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Alteração ao caso adicionada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_compge_individual", kwargs={'pk': pk}))

    context = {
        'form': form,
        'pessoa': pessoa,
    }
    return render(request, 'infoboard/covid19/unidade/casos/compge/adicionar_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_compge_casos, login_url='/acesso_negado/')
def cv19_casos_compge_individual_editar(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    caso = get_object_or_404(CV19_Casos, id=pkk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, instance=caso)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Alteração ao caso editada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_compge_individual", kwargs={'pk': pk}))

    context = {
        'form': form,
        'pessoa': pessoa,
        'caso': caso,
    }
    return render(request, 'infoboard/covid19/unidade/casos/compge/editar_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_compge_casos, login_url='/acesso_negado/')
def cv19_casos_compge_individual_apagar(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    caso = get_object_or_404(CV19_Casos, id=pkk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, instance=caso)

    if request.method == 'POST':
        caso.delete()
        messages.success(request, 'Entrada apagada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_compge"))

    context = {
        'form': form,
        'pessoa': pessoa,
        'caso': caso,
    }
    return render(request, 'infoboard/covid19/unidade/casos/compge/apagar_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_casos, login_url='/acesso_negado/')
def cv19_casos_btm(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()
    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    nao_verificado = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(verificacao_btm=False) | Q(verificacao_btm__isnull=True))).order_by('-adicionado')

    nr_nao_verificado = nao_verificado.count()

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c))

    contactos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Contacto"))

    nr_contactos = contactos.count()

    suspeitos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito"))

    nr_suspeitos = suspeitos.count()

    suspeitos_validados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito Validado"))

    nr_suspeitos_validados = suspeitos_validados.count()

    infirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Infirmado"))

    nr_infirmados = infirmados.count()

    confirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Confirmado"))

    nr_confirmados = confirmados.count()

    recuperados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado"))

    nr_recuperados = recuperados.count()

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,

        'nao_verificado': nao_verificado,
        'nr_nao_verificado': nr_nao_verificado,

        'nr_contactos': nr_contactos,
        'nr_suspeitos': nr_suspeitos,
        'nr_suspeitos_validados': nr_suspeitos_validados,
        'nr_infirmados': nr_infirmados,
        'nr_confirmados': nr_confirmados,
        'nr_recuperados': nr_recuperados,

        'contactos': contactos,
        'suspeitos': suspeitos,
        'suspeitos_validados': suspeitos_validados,
        'infirmados': infirmados,
        'recuperados': recuperados,
        'confirmados': confirmados,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_casos, login_url='/acesso_negado/')
def cv19_casos_btm_imprimir(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()

    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c))

    nr_contactos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Contacto")).count()

    nr_suspeitos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito")).count()

    nr_suspeitos_validados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito Validado")).count()

    nr_infirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Infirmado")).count()

    nr_confirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Confirmado")).count()

    nr_recuperados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado")).count()

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,
        'nr_contactos': nr_contactos,
        'nr_suspeitos': nr_suspeitos,
        'nr_suspeitos_validados': nr_suspeitos_validados,
        'nr_infirmados': nr_infirmados,
        'nr_confirmados': nr_confirmados,
        'nr_recuperados': nr_recuperados,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_casos, login_url='/acesso_negado/')
def cv19_casos_btm_global(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()
    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    nao_verificado = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(verificacao_sois=False) | Q(verificacao_btm__isnull=True))).order_by('-adicionado')

    nr_nao_verificado = nao_verificado.count()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa',
                                           'data_inicio_caso')

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,

        'nao_verificado': nao_verificado,
        'nr_nao_verificado': nr_nao_verificado,

    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/lista_global.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_casos, login_url='/acesso_negado/')
def cv19_casos_btm_global_imprimir(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()
    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    nao_verificado = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(verificacao_sois=False) | Q(verificacao_btm__isnull=True))).order_by('-adicionado')

    nr_nao_verificado = nao_verificado.count()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa',
                                           'data_inicio_caso')

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,

        'nao_verificado': nao_verificado,
        'nr_nao_verificado': nr_nao_verificado,

    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/imprimir_global.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_casos, login_url='/acesso_negado/')
def cv19_casos_btm_adicionar(request, pk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Caso adicionado com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_btm"))

    context = {
        'form': form,
        'pessoa': pessoa,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_casos, login_url='/acesso_negado/')
def cv19_casos_btm_individual(request, pk=None):
    pessoa = get_object_or_404(PessoaVinculada, id=pk)
    ultimo_relato = CV19_Casos.objects.filter(user_id=pk).latest('adicionado')
    casos = CV19_Casos.objects.filter(Q(user_id=pk)).order_by('-data_inicio_caso')
    context = {
        'casos': casos,
        'ultimo_relato': ultimo_relato,
        'pessoa': pessoa,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/lista_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_casos, login_url='/acesso_negado/')
def cv19_casos_btm_individual_relatorio(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    relatorio = get_object_or_404(CV19_Casos, id=pkk)
    context = {
        'relatorio': relatorio,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/relatorio.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_casos, login_url='/acesso_negado/')
def cv19_casos_btm_individual_adicionar(request, pk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Alteração ao caso adicionada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_btm_individual", kwargs={'pk': pk}))

    context = {
        'form': form,
        'pessoa': pessoa,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/adicionar_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_casos, login_url='/acesso_negado/')
def cv19_casos_btm_individual_editar(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    caso = get_object_or_404(CV19_Casos, id=pkk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, instance=caso)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Alteração ao caso editada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_btm_individual", kwargs={'pk': pk}))

    context = {
        'form': form,
        'pessoa': pessoa,
        'caso': caso,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/editar_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_casos, login_url='/acesso_negado/')
def cv19_casos_btm_individual_apagar(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    caso = get_object_or_404(CV19_Casos, id=pkk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, instance=caso)

    if request.method == 'POST':
        caso.delete()
        messages.success(request, 'Entrada apagada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_btm"))

    context = {
        'form': form,
        'pessoa': pessoa,
        'caso': caso,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/apagar_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ccs_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ccs(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()
    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c))

    contactos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Contacto"))

    nr_contactos = contactos.count()

    suspeitos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito"))

    nr_suspeitos = suspeitos.count()

    suspeitos_validados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito Validado"))

    nr_suspeitos_validados = suspeitos_validados.count()

    infirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Infirmado"))

    nr_infirmados = infirmados.count()

    confirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Confirmado"))

    nr_confirmados = confirmados.count()

    recuperados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado"))

    nr_recuperados = recuperados.count()

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,

        'nr_contactos': nr_contactos,
        'nr_suspeitos': nr_suspeitos,
        'nr_suspeitos_validados': nr_suspeitos_validados,
        'nr_infirmados': nr_infirmados,
        'nr_confirmados': nr_confirmados,
        'nr_recuperados': nr_recuperados,

        'contactos': contactos,
        'suspeitos': suspeitos,
        'suspeitos_validados': suspeitos_validados,
        'infirmados': infirmados,
        'recuperados': recuperados,
        'confirmados': confirmados,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ccs/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ccs_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ccs_imprimir(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()

    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c))

    nr_contactos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Contacto")).count()

    nr_suspeitos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito")).count()

    nr_suspeitos_validados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito Validado")).count()

    nr_infirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Infirmado")).count()

    nr_confirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Confirmado")).count()

    nr_recuperados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado")).count()

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,
        'nr_contactos': nr_contactos,
        'nr_suspeitos': nr_suspeitos,
        'nr_suspeitos_validados': nr_suspeitos_validados,
        'nr_infirmados': nr_infirmados,
        'nr_confirmados': nr_confirmados,
        'nr_recuperados': nr_recuperados,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ccs/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ccs_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ccs_global(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()
    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    nao_verificado = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        (Q(verificacao_sois=False) | Q(verificacao_btm__isnull=True))).order_by('-adicionado')

    nr_nao_verificado = nao_verificado.count()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS")).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa',
                                           'data_inicio_caso')

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,

        'nao_verificado': nao_verificado,
        'nr_nao_verificado': nr_nao_verificado,

    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ccs/lista_global.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ccs_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ccs_global_imprimir(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()
    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    nao_verificado = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        (Q(verificacao_sois=False) | Q(verificacao_btm__isnull=True))).order_by('-adicionado')

    nr_nao_verificado = nao_verificado.count()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS")).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa',
                                           'data_inicio_caso')

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,

        'nao_verificado': nao_verificado,
        'nr_nao_verificado': nr_nao_verificado,

    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ccs/imprimir_global.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ccs_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ccs_adicionar(request, pk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Caso adicionado com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_btm_ccs"))

    context = {
        'form': form,
        'pessoa': pessoa,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ccs/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ccs_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ccs_individual(request, pk=None):
    pessoa = get_object_or_404(PessoaVinculada, id=pk)
    ultimo_relato = CV19_Casos.objects.filter(user_id=pk).latest('adicionado')
    casos = CV19_Casos.objects.filter(Q(user_id=pk)).order_by('-data_inicio_caso')
    context = {
        'casos': casos,
        'ultimo_relato': ultimo_relato,
        'pessoa': pessoa,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ccs/lista_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ccs_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ccs_individual_relatorio(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    relatorio = get_object_or_404(CV19_Casos, id=pkk)
    context = {
        'relatorio': relatorio,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ccs/relatorio.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ccs_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ccs_individual_adicionar(request, pk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Alteração ao caso adicionada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_btm_ccs_individual", kwargs={'pk': pk}))

    context = {
        'form': form,
        'pessoa': pessoa,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ccs/adicionar_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ccs_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ccs_individual_editar(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    caso = get_object_or_404(CV19_Casos, id=pkk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, instance=caso)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Alteração ao caso editada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_btm_ccs_individual", kwargs={'pk': pk}))

    context = {
        'form': form,
        'pessoa': pessoa,
        'caso': caso,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ccs/editar_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ccs_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ccs_individual_apagar(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    caso = get_object_or_404(CV19_Casos, id=pkk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, instance=caso)

    if request.method == 'POST':
        caso.delete()
        messages.success(request, 'Entrada apagada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_btm_ccs"))

    context = {
        'form': form,
        'pessoa': pessoa,
        'caso': caso,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ccs/apagar_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ctm_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ctm(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()
    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c))

    contactos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Contacto"))

    nr_contactos = contactos.count()

    suspeitos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito"))

    nr_suspeitos = suspeitos.count()

    suspeitos_validados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito Validado"))

    nr_suspeitos_validados = suspeitos_validados.count()

    infirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Infirmado"))

    nr_infirmados = infirmados.count()

    confirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Confirmado"))

    nr_confirmados = confirmados.count()

    recuperados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado"))

    nr_recuperados = recuperados.count()

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,

        'nr_contactos': nr_contactos,
        'nr_suspeitos': nr_suspeitos,
        'nr_suspeitos_validados': nr_suspeitos_validados,
        'nr_infirmados': nr_infirmados,
        'nr_confirmados': nr_confirmados,
        'nr_recuperados': nr_recuperados,

        'contactos': contactos,
        'suspeitos': suspeitos,
        'suspeitos_validados': suspeitos_validados,
        'infirmados': infirmados,
        'recuperados': recuperados,
        'confirmados': confirmados,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ctm/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ctm_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ctm_imprimir(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()

    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c))

    nr_contactos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Contacto")).count()

    nr_suspeitos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito")).count()

    nr_suspeitos_validados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito Validado")).count()

    nr_infirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Infirmado")).count()

    nr_confirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Confirmado")).count()

    nr_recuperados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado")).count()

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,
        'nr_contactos': nr_contactos,
        'nr_suspeitos': nr_suspeitos,
        'nr_suspeitos_validados': nr_suspeitos_validados,
        'nr_infirmados': nr_infirmados,
        'nr_confirmados': nr_confirmados,
        'nr_recuperados': nr_recuperados,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ctm/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ctm_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ctm_global(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()
    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    nao_verificado = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        (Q(verificacao_sois=False) | Q(verificacao_btm__isnull=True))).order_by('-adicionado')

    nr_nao_verificado = nao_verificado.count()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm")).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa',
                                           'data_inicio_caso')

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,

        'nao_verificado': nao_verificado,
        'nr_nao_verificado': nr_nao_verificado,

    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ctm/lista_global.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ctm_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ctm_global_imprimir(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()
    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    nao_verificado = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        (Q(verificacao_sois=False) | Q(verificacao_btm__isnull=True))).order_by('-adicionado')

    nr_nao_verificado = nao_verificado.count()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm")).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa',
                                           'data_inicio_caso')

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,

        'nao_verificado': nao_verificado,
        'nr_nao_verificado': nr_nao_verificado,

    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ctm/imprimir_global.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ctm_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ctm_adicionar(request, pk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Caso adicionado com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_btm_ctm"))

    context = {
        'form': form,
        'pessoa': pessoa,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ctm/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ctm_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ctm_individual(request, pk=None):
    pessoa = get_object_or_404(PessoaVinculada, id=pk)
    ultimo_relato = CV19_Casos.objects.filter(user_id=pk).latest('adicionado')
    casos = CV19_Casos.objects.filter(Q(user_id=pk)).order_by('-data_inicio_caso')
    context = {
        'casos': casos,
        'ultimo_relato': ultimo_relato,
        'pessoa': pessoa,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ctm/lista_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ctm_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ctm_individual_relatorio(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    relatorio = get_object_or_404(CV19_Casos, id=pkk)
    context = {
        'relatorio': relatorio,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ctm/relatorio.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ctm_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ctm_individual_adicionar(request, pk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Alteração ao caso adicionada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_btm_ctm_individual", kwargs={'pk': pk}))

    context = {
        'form': form,
        'pessoa': pessoa,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ctm/adicionar_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ctm_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ctm_individual_editar(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    caso = get_object_or_404(CV19_Casos, id=pkk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, instance=caso)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Alteração ao caso editada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_btm_ctm_individual", kwargs={'pk': pk}))

    context = {
        'form': form,
        'pessoa': pessoa,
        'caso': caso,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ctm/editar_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ctm_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ctm_individual_apagar(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    caso = get_object_or_404(CV19_Casos, id=pkk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, instance=caso)

    if request.method == 'POST':
        caso.delete()
        messages.success(request, 'Entrada apagada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_btm_ctm"))

    context = {
        'form': form,
        'pessoa': pessoa,
        'caso': caso,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ctm/apagar_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ctmap_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ctmap(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()
    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c))

    contactos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Contacto"))

    nr_contactos = contactos.count()

    suspeitos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito"))

    nr_suspeitos = suspeitos.count()

    suspeitos_validados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito Validado"))

    nr_suspeitos_validados = suspeitos_validados.count()

    infirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Infirmado"))

    nr_infirmados = infirmados.count()

    confirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Confirmado"))

    nr_confirmados = confirmados.count()

    recuperados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado"))

    nr_recuperados = recuperados.count()

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,

        'nr_contactos': nr_contactos,
        'nr_suspeitos': nr_suspeitos,
        'nr_suspeitos_validados': nr_suspeitos_validados,
        'nr_infirmados': nr_infirmados,
        'nr_confirmados': nr_confirmados,
        'nr_recuperados': nr_recuperados,

        'contactos': contactos,
        'suspeitos': suspeitos,
        'suspeitos_validados': suspeitos_validados,
        'infirmados': infirmados,
        'recuperados': recuperados,
        'confirmados': confirmados,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ctmap/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ctmap_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ctmap_imprimir(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()

    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c))

    nr_contactos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Contacto")).count()

    nr_suspeitos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito")).count()

    nr_suspeitos_validados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Suspeito Validado")).count()

    nr_infirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Infirmado")).count()

    nr_confirmados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(data_inicio_caso__lte=data_c) &
        Q(data_fim_caso__gte=data_c) &
        Q(caso="Confirmado")).count()

    nr_recuperados = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(data_fim_caso__lte=hoje) &
        Q(caso="Recuperado")).count()

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,
        'nr_contactos': nr_contactos,
        'nr_suspeitos': nr_suspeitos,
        'nr_suspeitos_validados': nr_suspeitos_validados,
        'nr_infirmados': nr_infirmados,
        'nr_confirmados': nr_confirmados,
        'nr_recuperados': nr_recuperados,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ctmap/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ctmap_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ctmap_global(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()
    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    nao_verificado = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        (Q(verificacao_sois=False) | Q(verificacao_btm__isnull=True))).order_by('-adicionado')

    nr_nao_verificado = nao_verificado.count()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa',
                                           'data_inicio_caso')

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,

        'nao_verificado': nao_verificado,
        'nr_nao_verificado': nr_nao_verificado,

    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ctmap/lista_global.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ctmap_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ctmap_global_imprimir(request):
    data = request.GET.get('data')
    hoje = timezone.now().date()
    if data != '' and data is not None:
        data_c = datetime.strptime(data, "%d/%m/%Y")
    else:
        data_c = timezone.now().date()

    nao_verificado = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        (Q(verificacao_sois=False) | Q(verificacao_btm__isnull=True))).order_by('-adicionado')

    nr_nao_verificado = nao_verificado.count()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    casos = CV19_Casos.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa',
                                           'data_inicio_caso')

    casos_filter = CV19_CasosFilter(request.GET, queryset=casos)

    context = {
        'data_c': data_c,
        'casos': casos,
        'casos_filter': casos_filter,
        'pessoas_vinculadas': pessoas_vinculadas,

        'nao_verificado': nao_verificado,
        'nr_nao_verificado': nr_nao_verificado,

    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ctmap/imprimir_global.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ctmap_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ctmap_adicionar(request, pk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Caso adicionado com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_btm_ctmap"))

    context = {
        'form': form,
        'pessoa': pessoa,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ctmap/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ctmap_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ctmap_individual(request, pk=None):
    pessoa = get_object_or_404(PessoaVinculada, id=pk)
    ultimo_relato = CV19_Casos.objects.filter(user_id=pk).latest('adicionado')
    casos = CV19_Casos.objects.filter(Q(user_id=pk)).order_by('-data_inicio_caso')
    context = {
        'casos': casos,
        'ultimo_relato': ultimo_relato,
        'pessoa': pessoa,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ctmap/lista_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ctmap_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ctmap_individual_relatorio(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    relatorio = get_object_or_404(CV19_Casos, id=pkk)
    context = {
        'relatorio': relatorio,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ctmap/relatorio.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ctmap_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ctmap_individual_adicionar(request, pk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Alteração ao caso adicionada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_btm_ctmap_individual", kwargs={'pk': pk}))

    context = {
        'form': form,
        'pessoa': pessoa,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ctmap/adicionar_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ctmap_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ctmap_individual_editar(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    caso = get_object_or_404(CV19_Casos, id=pkk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, instance=caso)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Alteração ao caso editada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_btm_ctmap_individual", kwargs={'pk': pk}))

    context = {
        'form': form,
        'pessoa': pessoa,
        'caso': caso,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ctmap/editar_individual.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_covid19_btm_ctmap_casos, login_url='/acesso_negado/')
def cv19_casos_btm_ctmap_individual_apagar(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    caso = get_object_or_404(CV19_Casos, id=pkk)
    form = CV19_CasosForm(request.POST or None, request.FILES or None, instance=caso)

    if request.method == 'POST':
        caso.delete()
        messages.success(request, 'Entrada apagada com sucesso!')
        return HttpResponseRedirect(reverse("cv19_casos_btm_ctmap"))

    context = {
        'form': form,
        'pessoa': pessoa,
        'caso': caso,
    }
    return render(request, 'infoboard/covid19/unidade/casos/btm/ctmap/apagar_individual.html', context)
