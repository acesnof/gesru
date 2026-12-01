from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.permissoes import admin_em_secpes_pessoal_sarg_pessoal
from django.db.models import Q, Count, F, Max
from datetime import timedelta
from modulos.qop.models import QOPCargoPostoPessoal
from datetime import timedelta, date
from django.db.models import Sum
from django.db.models import Count
from django.db.models.functions import TruncMonth, TruncDay
import json
from django.http import JsonResponse


# Pessoas Vinculadas - Lista
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_controlo_faltas_civis(request):
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()

    data_ano = request.GET.get('data_ano')

    data_mes = request.GET.get('data_mes')

    if data_ano != '' and data_ano is not None:
        data_ano = data_ano
    else:
        data_ano = timezone.now().year

    if data_mes != '' and data_mes is not None:
        data_mes = data_mes
    else:
        data_mes = timezone.now().month

    faltas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(artigo_faltas_civis__artigo__isnull=False) &
        Q(data_hora_inicio__year__lte=data_ano) &
        Q(data_hora_fim__year__gte=data_ano) &
        Q(data_hora_inicio__month__lte=data_mes) &
        Q(data_hora_fim__month__gte=data_mes))

    context = {
        'situacoes_faltas_civis': situacoes_faltas_civis,
        'faltas': faltas,
        'data_ano': data_ano,
        'data_mes': data_mes,
    }

    return render(request,
                  'gestao/comum/situacoes_diarias/gestao/coletivo/controlo_faltas_civis/faltas_civis.html',
                  context)
