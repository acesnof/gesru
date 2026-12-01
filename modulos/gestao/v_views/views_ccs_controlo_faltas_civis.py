from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.permissoes import admin_ccs_adj_cmdt_faltas_civis
from django.db.models import Q, Count, F, Max
from datetime import timedelta
from modulos.qop.models import QOPCargoPostoPessoal
from datetime import timedelta, date
from django.db.models import Sum
from django.db.models import Count
from django.db.models.functions import TruncMonth, TruncDay
import json
from django.http import JsonResponse
import calendar
import datetime as _dt  # módulo datetime (o nome datetime vem como classe pelas importações com *)


# Pessoas Vinculadas - Lista
@login_required(login_url="/login/")
@user_passes_test(admin_ccs_adj_cmdt_faltas_civis, login_url='/acesso_negado/')
def ccs_controlo_faltas_civis(request):
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = _dt.datetime.strptime(data, "%m/%Y")
        data_ano = data_convertida.year
        data_mes = data_convertida.month
    else:
        data_convertida = timezone.now()
        data_ano = data_convertida.year
        data_mes = data_convertida.month

    if data_convertida.month == 1 or data_convertida.month == 3 or data_convertida.month == 5 or data_convertida.month == 7 or data_convertida.month == 8 or data_convertida.month == 10 or data_convertida.month == 12:

        inicio = _dt.date(data_ano, data_mes, 1)
        fim = _dt.date(data_ano, data_mes, 31)

        faltas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            Q(artigo_faltas_civis__artigo__isnull=False) &
            ((Q(data_hora_inicio__gte=inicio) & Q(data_hora_fim__lte=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__lte=fim) & Q(data_hora_fim__gte=inicio)) |
             (Q(data_hora_inicio__gte=inicio) & Q(data_hora_inicio__lte=fim) & Q(data_hora_fim__gt=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__gt=fim))))

        context = {
            'situacoes_faltas_civis': situacoes_faltas_civis,
            'faltas': faltas,
            'data_ano': data_ano,
            'data_mes': data_mes,
            'data_convertida': data_convertida,
        }

        return render(request, 'gestao/comum/situacoes_diarias/gestao/coletivo/controlo_faltas_civis/faltas_civis_ccs.html', context)

    elif data_convertida.month == 4 or data_convertida.month == 6 or data_convertida.month == 9 or data_convertida.month == 11:

        inicio = _dt.date(data_ano, data_mes, 1)
        fim = _dt.date(data_ano, data_mes, 30)

        faltas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            Q(artigo_faltas_civis__artigo__isnull=False) &
            ((Q(data_hora_inicio__gte=inicio) & Q(data_hora_fim__lte=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__lte=fim) & Q(data_hora_fim__gte=inicio)) |
             (Q(data_hora_inicio__gte=inicio) & Q(data_hora_inicio__lte=fim) & Q(data_hora_fim__gt=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__gt=fim))))

        context = {
            'situacoes_faltas_civis': situacoes_faltas_civis,
            'faltas': faltas,
            'data_ano': data_ano,
            'data_mes': data_mes,
            'data_convertida': data_convertida,
        }

        return render(request, 'gestao/comum/situacoes_diarias/gestao/coletivo/controlo_faltas_civis/faltas_civis_ccs.html', context)

    elif data_convertida.month == 2:
        if calendar.isleap(data_convertida.year):
            bissexto = 1
            inicio = _dt.date(data_ano, data_mes, 1)
            fim = _dt.date(data_ano, data_mes, 29)
        else:
            bissexto = 0
            inicio = _dt.date(data_ano, data_mes, 1)
            fim = _dt.date(data_ano, data_mes, 28)

        faltas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            Q(artigo_faltas_civis__artigo__isnull=False) &
            ((Q(data_hora_inicio__gte=inicio) & Q(data_hora_fim__lte=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__lte=fim) & Q(data_hora_fim__gte=inicio)) |
             (Q(data_hora_inicio__gte=inicio) & Q(data_hora_inicio__lte=fim) & Q(data_hora_fim__gt=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__gt=fim))))

        context = {
            'situacoes_faltas_civis': situacoes_faltas_civis,
            'faltas': faltas,
            'data_ano': data_ano,
            'data_mes': data_mes,
            'bissexto': bissexto,
            'data_convertida': data_convertida,
        }

        return render(request, 'gestao/comum/situacoes_diarias/gestao/coletivo/controlo_faltas_civis/faltas_civis_ccs.html', context)
