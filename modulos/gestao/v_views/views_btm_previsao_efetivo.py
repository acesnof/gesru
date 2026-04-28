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


# Gestão de Efetivos - Presentes
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    else:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=presentes)

    context = {
        'presentes': presentes,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/lista.html',
                  context)


# Gestão de Efetivos - Presentes - Orgânicos
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    else:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=presentes)

    context = {
        'presentes': presentes,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/organico/lista.html',
                  context)


# Gestão de Efetivos - Presentes - Não Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_nao_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    else:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=presentes)

    context = {
        'presentes': presentes,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/nao_organico/lista.html',
                  context)


# Gestão de Efetivos - Presentes - Oficiais
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_oficiais(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    else:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=presentes)

    context = {
        'presentes': presentes,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/oficiais.html',
                  context)


# Gestão de Efetivos - Presentes - Oficiais - Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_oficiais_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    else:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=presentes)

    context = {
        'presentes': presentes,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/organico/oficiais.html',
                  context)


# Gestão de Efetivos - Presentes - Oficiais - Não Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_oficiais_nao_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    else:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=presentes)

    context = {
        'presentes': presentes,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/nao_organico/oficiais.html',
                  context)


# Gestão de Efetivos - Presentes - Sargentos
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_sargentos(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    else:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=presentes)

    context = {
        'presentes': presentes,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/sargentos.html',
                  context)


# Gestão de Efetivos - Presentes - Sargentos - Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_sargentos_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    else:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=presentes)

    context = {
        'presentes': presentes,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/organico/sargentos.html',
                  context)


# Gestão de Efetivos - Presentes - Sargentos - Não Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_sargentos_nao_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    else:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=presentes)

    context = {
        'presentes': presentes,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/nao_organico/sargentos.html',
                  context)


# Gestão de Efetivos - Presentes - Praças
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_pracas(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(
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
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(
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
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    else:
        presentes = PessoaVinculada.objects.filter(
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
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=presentes)

    context = {
        'presentes': presentes,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/pracas.html',
                  context)


# Gestão de Efetivos - Presentes - Praças - Orgâncio
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_pracas_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    else:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=presentes)

    context = {
        'presentes': presentes,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/organico/pracas.html',
                  context)


# Gestão de Efetivos - Presentes - Praças - Não Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_pracas_nao_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    else:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=presentes)

    context = {
        'presentes': presentes,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/nao_organico/pracas.html',
                  context)


# Gestão de Efetivos - Presentes - Civis
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_civis(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    else:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=presentes)

    context = {
        'presentes': presentes,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/civis.html',
                  context)


# Gestão de Efetivos - Presentes - Civis - Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_civis_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    else:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=presentes)

    context = {
        'presentes': presentes,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/organico/civis.html',
                  context)


# Gestão de Efetivos - Presentes - Civis - Não Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_civis_nao_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))
    else:
        presentes = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ).difference(PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False)
            &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        ))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=presentes)

    context = {
        'presentes': presentes,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/nao_organico/civis.html',
                  context)


# Gestão de Efetivos - Ausentes
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_ausentes(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    elif situacoes_diarias_check == "Licença" and not previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    else:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )


    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=ausentes)
    total_ausentes = ausentes.count()

    context = {
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'total_ausentes': total_ausentes,
        'previsao': previsao,
        'situacoes_diarias_get': situacoes_diarias_get,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/lista.html',
                  context)


# Gestão de Efetivos - Ausentes - Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_ausentes_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    elif situacoes_diarias_check == "Licença" and not previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    else:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=ausentes)
    total_ausentes = ausentes.count()

    context = {
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'total_ausentes': total_ausentes,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/organico/lista.html',
                  context)


# Gestão de Efetivos - Ausentes - Não Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_ausentes_nao_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    elif situacoes_diarias_check == "Licença" and not previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    else:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=ausentes)
    total_ausentes = ausentes.count()

    context = {
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'total_ausentes': total_ausentes,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/nao_organico/lista.html',
                  context)


# Gestão de Efetivos - Ausentes - Oficiais
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_ausentes_oficiais(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    elif situacoes_diarias_check == "Licença" and not previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    else:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=ausentes)
    total_ausentes = ausentes.count()

    context = {
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'total_ausentes': total_ausentes,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/oficiais.html',
                  context)


# Gestão de Efetivos - Ausentes - Oficiais - Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_ausentes_oficiais_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    elif situacoes_diarias_check == "Licença" and not previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    else:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=ausentes)
    total_ausentes = ausentes.count()

    context = {
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'total_ausentes': total_ausentes,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/organico/oficiais.html',
                  context)


# Gestão de Efetivos - Ausentes - Oficiais - Não Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_ausentes_oficiais_nao_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    elif situacoes_diarias_check == "Licença" and not previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    else:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=ausentes)
    total_ausentes = ausentes.count()

    context = {
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'total_ausentes': total_ausentes,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/nao_organico/oficiais.html',
                  context)


# Gestão de Efetivos - Ausentes - Sargentos
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_ausentes_sargentos(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    elif situacoes_diarias_check == "Licença" and not previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    else:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=ausentes)
    total_ausentes = ausentes.count()

    context = {
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'total_ausentes': total_ausentes,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/sargentos.html',
                  context)


# Gestão de Efetivos - Ausentes - Sargentos - Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_ausentes_sargentos_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    elif situacoes_diarias_check == "Licença" and not previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    else:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=ausentes)
    total_ausentes = ausentes.count()

    context = {
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'total_ausentes': total_ausentes,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/organico/sargentos.html',
                  context)


# Gestão de Efetivos - Ausentes - Sargentos - Não Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_ausentes_sargentos_nao_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    elif situacoes_diarias_check == "Licença" and not previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    else:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=ausentes)
    total_ausentes = ausentes.count()

    context = {
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'total_ausentes': total_ausentes,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/nao_organico/sargentos.html',
                  context)


# Gestão de Efetivos - Ausentes - Praças
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_ausentes_pracas(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    elif situacoes_diarias_check == "Licença" and not previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    else:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=ausentes)
    total_ausentes = ausentes.count()

    context = {
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'total_ausentes': total_ausentes,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/pracas.html',
                  context)


# Gestão de Efetivos - Ausentes - Praças - Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_ausentes_pracas_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    elif situacoes_diarias_check == "Licença" and not previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    else:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=ausentes)
    total_ausentes = ausentes.count()

    context = {
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'total_ausentes': total_ausentes,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/organico/pracas.html',
                  context)


# Gestão de Efetivos - Ausentes - Praças - Não Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_ausentes_pracas_nao_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    elif situacoes_diarias_check == "Licença" and not previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False) & Q(verificacao=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    else:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=ausentes)
    total_ausentes = ausentes.count()

    context = {
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'total_ausentes': total_ausentes,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/nao_organico/pracas.html',
                  context)


# Gestão de Efetivos - Ausentes - Civis
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_ausentes_civis(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    elif situacoes_diarias_check == "Licença" and not previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    else:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=ausentes)
    total_ausentes = ausentes.count()

    context = {
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'total_ausentes': total_ausentes,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/civis.html',
                  context)


# Gestão de Efetivos - Ausentes - Civis - Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_ausentes_civis_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    elif situacoes_diarias_check == "Licença" and not previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    else:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=ausentes)
    total_ausentes = ausentes.count()

    context = {
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'total_ausentes': total_ausentes,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/organico/civis.html',
                  context)


# Gestão de Efetivos - Ausentes - Civis - Não Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_ausentes_civis_nao_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    elif situacoes_diarias_check == "Licença" and not previsao:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False) & Q(verificacao=True)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )
    else:
        ausentes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False)
            &
            Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
            &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True)
            &
            Q(data_hora_inicio__lte=data_convertida)
            &
            Q(data_hora_fim__gt=data_convertida) & Q(anulado=False) & Q(transitar=False)
            &
            Q(situacao_diaria__presente=False)
            & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=ausentes)
    total_ausentes = ausentes.count()

    context = {
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'total_ausentes': total_ausentes,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/nao_organico/civis.html',
                  context)


# Gestão de Efetivos - Presentes - Indisponíveis
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_indisponiveis(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    presentes_indisponiveis = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        data_hora_inicio__lte=data_convertida) & Q(
        data_hora_fim__gt=data_convertida) & Q(
        situacao_diaria__presente=True))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_indisponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/lista.html',
                  context)


# Gestão de Efetivos - Presentes - Indisponíveis - Orgânicos
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_indisponiveis_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    presentes_indisponiveis = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        data_hora_inicio__lte=data_convertida) & Q(
        data_hora_fim__gt=data_convertida) & Q(
        situacao_diaria__presente=True))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_indisponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/organico/lista.html',
                  context)


# Gestão de Efetivos - Presentes - Indisponíveis -Não Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_indisponiveis_nao_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    presentes_indisponiveis = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        data_hora_inicio__lte=data_convertida) & Q(
        data_hora_fim__gt=data_convertida) & Q(
        situacao_diaria__presente=True))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_indisponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/nao_organico/lista.html',
                  context)


# Gestão de Efetivos - Presentes - Indisponíveis - Oficiais
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_indisponiveis_oficiais(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    presentes_indisponiveis = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        data_hora_inicio__lte=data_convertida) & Q(
        data_hora_fim__gt=data_convertida) & Q(
        situacao_diaria__presente=True))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_indisponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/oficiais.html',
                  context)


# Gestão de Efetivos - Presentes - Indisponíveis -Oficiais - Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_indisponiveis_oficiais_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    presentes_indisponiveis = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        data_hora_inicio__lte=data_convertida) & Q(
        data_hora_fim__gt=data_convertida) & Q(
        situacao_diaria__presente=True))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_indisponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/organico/oficiais.html',
                  context)


# Gestão de Efetivos - Presentes - Indisponíveis -Oficiais - Não Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_indisponiveis_oficiais_nao_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    presentes_indisponiveis = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        data_hora_inicio__lte=data_convertida) & Q(
        data_hora_fim__gt=data_convertida) & Q(
        situacao_diaria__presente=True))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_indisponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/nao_organico/oficiais.html',
                  context)


# Gestão de Efetivos - Presentes - Indisponíveis -Sargentos
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_indisponiveis_sargentos(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    presentes_indisponiveis = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        data_hora_inicio__lte=data_convertida) & Q(
        data_hora_fim__gt=data_convertida) & Q(
        situacao_diaria__presente=True))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_indisponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/sargentos.html',
                  context)


# Gestão de Efetivos - Presentes - Indisponíveis -Sargentos - Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_indisponiveis_sargentos_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    presentes_indisponiveis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        data_hora_inicio__lte=data_convertida) & Q(
        data_hora_fim__gt=data_convertida) & Q(
        situacao_diaria__presente=True))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_indisponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/organico/sargentos.html',
                  context)


# Gestão de Efetivos - Presentes - Indisponíveis -Sargentos - Não Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_indisponiveis_sargentos_nao_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    presentes_indisponiveis = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        data_hora_inicio__lte=data_convertida) & Q(
        data_hora_fim__gt=data_convertida) & Q(
        situacao_diaria__presente=True))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_indisponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/nao_organico/sargentos.html',
                  context)


# Gestão de Efetivos - Presentes - Indisponíveis -Praças
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_indisponiveis_pracas(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    presentes_indisponiveis = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        data_hora_inicio__lte=data_convertida) & Q(
        data_hora_fim__gt=data_convertida) & Q(
        situacao_diaria__presente=True))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_indisponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/pracas.html',
                  context)


# Gestão de Efetivos - Presentes - Indisponíveis -Praças - Orgâncio
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_indisponiveis_pracas_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    presentes_indisponiveis = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        data_hora_inicio__lte=data_convertida) & Q(
        data_hora_fim__gt=data_convertida) & Q(
        situacao_diaria__presente=True))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_indisponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/organico/pracas.html',
                  context)


# Gestão de Efetivos - Presentes - Indisponíveis -Praças - Não Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_indisponiveis_pracas_nao_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    presentes_indisponiveis = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        data_hora_inicio__lte=data_convertida) & Q(
        data_hora_fim__gt=data_convertida) & Q(
        situacao_diaria__presente=True))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_indisponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/nao_organico/pracas.html',
                  context)


# Gestão de Efetivos - Presentes - Indisponíveis -Civis
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_indisponiveis_civis(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    presentes_indisponiveis = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        data_hora_inicio__lte=data_convertida) & Q(
        data_hora_fim__gt=data_convertida) & Q(
        situacao_diaria__presente=True))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_indisponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/civis.html',
                  context)


# Gestão de Efetivos - Presentes - Indisponíveis -Civis - Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_indisponiveis_civis_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    presentes_indisponiveis = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        data_hora_inicio__lte=data_convertida) & Q(
        data_hora_fim__gt=data_convertida) & Q(
        situacao_diaria__presente=True))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_indisponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/organico/civis.html',
                  context)


# Gestão de Efetivos - Presentes - Indisponíveis -Civis - Não Orgânico
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_indisponiveis_civis_nao_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    presentes_indisponiveis = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        data_hora_inicio__lte=data_convertida) & Q(
        data_hora_fim__gt=data_convertida) & Q(
        situacao_diaria__presente=True))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_indisponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/nao_organico/civis.html',
                  context)


# Gestão de Efetivos - Presentes - Disponíveis

@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_disponiveis(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    else:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))

    presentes_indisponiveis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=True))

    presentes_disponiveis = presentes.difference(presentes_indisponiveis)

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_disponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'previsao': previsao,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/lista.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_disponiveis_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    else:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))

    presentes_indisponiveis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=True))

    presentes_disponiveis = presentes.difference(presentes_indisponiveis)

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_disponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'previsao': previsao,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/organico/lista.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_disponiveis_nao_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    else:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))

    presentes_indisponiveis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=True))

    presentes_disponiveis = presentes.difference(presentes_indisponiveis)

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_disponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'previsao': previsao,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/nao_organico/lista.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_disponiveis_oficiais(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    else:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))

    presentes_indisponiveis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=True))

    presentes_disponiveis = presentes.difference(presentes_indisponiveis)

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_disponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'previsao': previsao,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/oficiais.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_disponiveis_oficiais_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    else:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))

    presentes_indisponiveis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=True))

    presentes_disponiveis = presentes.difference(presentes_indisponiveis)

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_disponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'previsao': previsao,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/organico/oficiais.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_disponiveis_oficiais_nao_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    else:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))

    presentes_indisponiveis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=True))

    presentes_disponiveis = presentes.difference(presentes_indisponiveis)

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_disponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'previsao': previsao,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/nao_organico/oficiais.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_disponiveis_sargentos(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    else:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))

    presentes_indisponiveis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=True))

    presentes_disponiveis = presentes.difference(presentes_indisponiveis)

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_disponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/sargentos.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_disponiveis_sargentos_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    else:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))

    presentes_indisponiveis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=True))

    presentes_disponiveis = presentes.difference(presentes_indisponiveis)

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_disponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/organico/sargentos.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_disponiveis_sargentos_nao_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    else:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))

    presentes_indisponiveis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=True))

    presentes_disponiveis = presentes.difference(presentes_indisponiveis)

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_disponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/nao_organico/sargentos.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_disponiveis_pracas(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    else:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))

    presentes_indisponiveis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=True))

    presentes_disponiveis = presentes.difference(presentes_indisponiveis)

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_disponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/pracas.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_disponiveis_pracas_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    else:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))

    presentes_indisponiveis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=True))

    presentes_disponiveis = presentes.difference(presentes_indisponiveis)

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_disponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/organico/pracas.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_disponiveis_pracas_nao_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    else:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))

    presentes_indisponiveis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=True))

    presentes_disponiveis = presentes.difference(presentes_indisponiveis)

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_disponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/nao_organico/pracas.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_disponiveis_civis(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False)& Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    else:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))

    presentes_indisponiveis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=True))

    presentes_disponiveis = presentes.difference(presentes_indisponiveis)

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_disponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/civis.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_disponiveis_civis_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    else:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))

    presentes_indisponiveis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=True))

    presentes_disponiveis = presentes.difference(presentes_indisponiveis)

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_disponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/organico/civis.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_previsao_efetivo_presentes_disponiveis_civis_nao_organico(request):

    situacoes_diarias_get = request.GET.get('situacoes_diarias')

    if situacoes_diarias_get != '' and situacoes_diarias_get is not None:
        situacoes_diarias_check = situacoes_diarias_get
    else:
        situacoes_diarias_check = ""
    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()
    previsao = data_convertida.date() > hoje.date()

    if previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    elif situacoes_diarias_check == "Licença" and not previsao:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))
    else:
        presentes = PessoaVinculada.objects.filter(Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).difference(
            PessoaVinculada.objects.filter(Q(
                user__pessoa_vinculada__conta_administrativa=False) & Q(
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
                user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
                user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__verificacao=True) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & (Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))))

    presentes_indisponiveis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=True))

    presentes_disponiveis = presentes.difference(presentes_indisponiveis)

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=presentes_disponiveis)

    context = {
        'presentes_indisponiveis': presentes_indisponiveis,
        'funcoes_organicas': funcoes_organicas,
        'data_convertida': data_convertida,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'previsao': previsao,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/nao_organico/civis.html',
                  context)
