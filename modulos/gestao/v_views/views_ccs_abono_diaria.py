from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.gestao.decorators import *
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


# Pessoas Vinculadas - Lista
@login_required(login_url="/login/")
@user_passes_test(admin_ccs_adj_cmdt, login_url='/acesso_negado/')
def ccs_abono_diaria(request):
    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%m/%Y")
        data_ano = data_convertida.year
        data_mes = data_convertida.month
    else:
        data_convertida = timezone.now()
        data_ano = data_convertida.year
        data_mes = data_convertida.month

    if data_convertida.month == 1 or data_convertida.month == 3 or data_convertida.month == 5 or data_convertida.month == 7 or data_convertida.month == 8 or data_convertida.month == 10 or data_convertida.month == 12:

        inicio = datetime.date(data_ano, data_mes, 1)
        fim = datetime.date(data_ano, data_mes, 31)

        abonos_ref = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            Q(situacao_diaria__observacoes="Refeitório") &
            ((Q(data_hora_inicio__gte=inicio) & Q(data_hora_fim__lte=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__lte=fim) & Q(data_hora_fim__gte=inicio)) |
             (Q(data_hora_inicio__gte=inicio) & Q(data_hora_inicio__lte=fim) & Q(data_hora_fim__gt=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__gt=fim)))).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'data_hora_inicio')

        abonos_quar = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            Q(situacao_diaria__observacoes="Quarteleiro") &
            ((Q(data_hora_inicio__gte=inicio) & Q(data_hora_fim__lte=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__lte=fim) & Q(data_hora_fim__gte=inicio)) |
             (Q(data_hora_inicio__gte=inicio) & Q(data_hora_inicio__lte=fim) & Q(data_hora_fim__gt=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__gt=fim)))).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'data_hora_inicio')

        abonos_plan = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            Q(situacao_diaria__observacoes="Plantão") &
            ((Q(data_hora_inicio__gte=inicio) & Q(data_hora_fim__lte=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__lte=fim) & Q(data_hora_fim__gte=inicio)) |
             (Q(data_hora_inicio__gte=inicio) & Q(data_hora_inicio__lte=fim) & Q(data_hora_fim__gt=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__gt=fim)))).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'data_hora_inicio')

        abonos_socor = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            Q(situacao_diaria__observacoes="Socorrista Dia") &
            ((Q(data_hora_inicio__gte=inicio) & Q(data_hora_fim__lte=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__lte=fim) & Q(data_hora_fim__gte=inicio)) |
             (Q(data_hora_inicio__gte=inicio) & Q(data_hora_inicio__lte=fim) & Q(data_hora_fim__gt=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__gt=fim)))).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'data_hora_inicio')

        context = {
            'abonos_ref': abonos_ref,
            'abonos_quar': abonos_quar,
            'abonos_plan': abonos_plan,
            'abonos_socor': abonos_socor,
            'data_ano': data_ano,
            'data_mes': data_mes,
            'data_convertida': data_convertida,
        }

        return render(request, 'gestao/ccs/secretaria/situacoes_diarias/gestao/coletivo/abono_diaria/abono_diaria.html', context)

    elif data_convertida.month == 4 or data_convertida.month == 6 or data_convertida.month == 9 or data_convertida.month == 11:

        inicio = datetime.date(data_ano, data_mes, 1)
        fim = datetime.date(data_ano, data_mes, 30)

        abonos_ref = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            Q(situacao_diaria__observacoes="Refeitório") &
            ((Q(data_hora_inicio__gte=inicio) & Q(data_hora_fim__lte=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__lte=fim) & Q(data_hora_fim__gte=inicio)) |
             (Q(data_hora_inicio__gte=inicio) & Q(data_hora_inicio__lte=fim) & Q(data_hora_fim__gt=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__gt=fim)))).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'data_hora_inicio')

        abonos_quar = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            Q(situacao_diaria__observacoes="Quarteleiro") &
            ((Q(data_hora_inicio__gte=inicio) & Q(data_hora_fim__lte=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__lte=fim) & Q(data_hora_fim__gte=inicio)) |
             (Q(data_hora_inicio__gte=inicio) & Q(data_hora_inicio__lte=fim) & Q(data_hora_fim__gt=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__gt=fim)))).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'data_hora_inicio')

        abonos_plan = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            Q(situacao_diaria__observacoes="Plantão") &
            ((Q(data_hora_inicio__gte=inicio) & Q(data_hora_fim__lte=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__lte=fim) & Q(data_hora_fim__gte=inicio)) |
             (Q(data_hora_inicio__gte=inicio) & Q(data_hora_inicio__lte=fim) & Q(data_hora_fim__gt=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__gt=fim)))).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'data_hora_inicio')

        abonos_socor = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            Q(situacao_diaria__observacoes="Socorrista Dia") &
            ((Q(data_hora_inicio__gte=inicio) & Q(data_hora_fim__lte=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__lte=fim) & Q(data_hora_fim__gte=inicio)) |
             (Q(data_hora_inicio__gte=inicio) & Q(data_hora_inicio__lte=fim) & Q(data_hora_fim__gt=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__gt=fim)))).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'data_hora_inicio')

        context = {
            'abonos_ref': abonos_ref,
            'abonos_quar': abonos_quar,
            'abonos_plan': abonos_plan,
            'abonos_socor': abonos_socor,
            'data_ano': data_ano,
            'data_mes': data_mes,
            'data_convertida': data_convertida,
        }

        return render(request, 'gestao/ccs/secretaria/situacoes_diarias/gestao/coletivo/abono_diaria/abono_diaria.html', context)

    elif data_convertida.month == 2:
        if calendar.isleap(data_convertida.year):
            bissexto = 1
            inicio = datetime.date(data_ano, data_mes, 1)
            fim = datetime.date(data_ano, data_mes, 29)
        else:
            bissexto = 0
            inicio = datetime.date(data_ano, data_mes, 1)
            fim = datetime.date(data_ano, data_mes, 28)

        abonos_ref = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            Q(situacao_diaria__observacoes="Refeitório") &
            ((Q(data_hora_inicio__gte=inicio) & Q(data_hora_fim__lte=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__lte=fim) & Q(data_hora_fim__gte=inicio)) |
             (Q(data_hora_inicio__gte=inicio) & Q(data_hora_inicio__lte=fim) & Q(data_hora_fim__gt=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__gt=fim)))).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        abonos_quar = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            Q(situacao_diaria__observacoes="Quarteleiro") &
            ((Q(data_hora_inicio__gte=inicio) & Q(data_hora_fim__lte=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__lte=fim) & Q(data_hora_fim__gte=inicio)) |
             (Q(data_hora_inicio__gte=inicio) & Q(data_hora_inicio__lte=fim) & Q(data_hora_fim__gt=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__gt=fim)))).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

        abonos_plan = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            Q(situacao_diaria__observacoes="Plantão") &
            ((Q(data_hora_inicio__gte=inicio) & Q(data_hora_fim__lte=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__lte=fim) & Q(data_hora_fim__gte=inicio)) |
             (Q(data_hora_inicio__gte=inicio) & Q(data_hora_inicio__lte=fim) & Q(data_hora_fim__gt=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__gt=fim)))).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'data_hora_inicio')

        abonos_socor = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            Q(situacao_diaria__observacoes="Socorrista Dia") &
            ((Q(data_hora_inicio__gte=inicio) & Q(data_hora_fim__lte=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__lte=fim) & Q(data_hora_fim__gte=inicio)) |
             (Q(data_hora_inicio__gte=inicio) & Q(data_hora_inicio__lte=fim) & Q(data_hora_fim__gt=fim)) |
             (Q(data_hora_inicio__lt=inicio) & Q(data_hora_fim__gt=fim)))).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'data_hora_inicio')

        context = {
            'abonos_ref': abonos_ref,
            'abonos_quar': abonos_quar,
            'abonos_plan': abonos_plan,
            'abonos_socor': abonos_socor,
            'data_ano': data_ano,
            'data_mes': data_mes,
            'bissexto': bissexto,
            'data_convertida': data_convertida,
        }

        return render(request, 'gestao/ccs/secretaria/situacoes_diarias/gestao/coletivo/abono_diaria/abono_diaria.html', context)
