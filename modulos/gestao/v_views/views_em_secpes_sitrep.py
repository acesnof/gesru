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
from openpyxl import load_workbook

# MDU

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_situacoes_diarias_sitrep(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = request.user.id

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()

    previsao = data_convertida.date() > hoje.date()

    sem_subunidade = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        Q(user__pessoa_vinculada_colocacao__subunidade__isnull=True)
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    aniversariantes = PessoaVinculadaNaturalidade.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) & Q(
        data_nascimento__month=timezone.now().month) & Q(
        data_nascimento__day=timezone.now().day))

    sem_gestao_contratual_check = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        (Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV") |
         Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC")) &
        Q(data_incorporacao__isnull=True)).count()

    gestao_contratual = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        (Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV") |
         Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC"))).order_by('user__pessoa_vinculada_colocacao__subunidade__ordem', 'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    em_secpes_nr_oficiais_efetivos_organicos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    em_secpes_nr_sargentos_efetivos_organicos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    em_secpes_nr_pracas_efetivos_organicos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    em_secpes_nr_civis_efetivos_organicos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    em_secpes_nr_efetivos_organicos = em_secpes_nr_oficiais_efetivos_organicos + em_secpes_nr_sargentos_efetivos_organicos + em_secpes_nr_pracas_efetivos_organicos + em_secpes_nr_civis_efetivos_organicos

    em_secpes_nr_oficiais_efetivos_nao_organicos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    em_secpes_nr_sargentos_efetivos_nao_organicos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    em_secpes_nr_pracas_efetivos_nao_organicos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    em_secpes_nr_civis_efetivos_nao_organicos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    em_secpes_nr_efetivos_nao_organicos = em_secpes_nr_oficiais_efetivos_nao_organicos + em_secpes_nr_sargentos_efetivos_nao_organicos + em_secpes_nr_pracas_efetivos_nao_organicos + em_secpes_nr_civis_efetivos_nao_organicos

    em_secpes_nr_oficiais_efetivos_adidos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    em_secpes_nr_sargentos_efetivos_adidos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    em_secpes_nr_pracas_efetivos_adidos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    em_secpes_nr_civis_efetivos_adidos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    em_secpes_nr_efetivos_adidos = em_secpes_nr_oficiais_efetivos_adidos + em_secpes_nr_sargentos_efetivos_adidos + em_secpes_nr_pracas_efetivos_adidos + em_secpes_nr_civis_efetivos_adidos

    em_secpes_nr_oficiais_efetivos = em_secpes_nr_oficiais_efetivos_organicos + em_secpes_nr_oficiais_efetivos_adidos
    em_secpes_nr_sargentos_efetivos = em_secpes_nr_sargentos_efetivos_organicos + em_secpes_nr_sargentos_efetivos_adidos
    em_secpes_nr_pracas_efetivos = em_secpes_nr_pracas_efetivos_organicos + em_secpes_nr_pracas_efetivos_adidos
    em_secpes_nr_civis_efetivos = em_secpes_nr_civis_efetivos_organicos + em_secpes_nr_civis_efetivos_adidos
    em_secpes_nr_efetivos = em_secpes_nr_efetivos_organicos + em_secpes_nr_efetivos_adidos

    if previsao:

        em_secpes_nr_oficiais_efetivos_licenca_dl10 = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="COVID19") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        em_secpes_nr_sargentos_efetivos_licenca_dl10 = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="COVID19") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        em_secpes_nr_pracas_efetivos_licenca_dl10 = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="COVID19") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        em_secpes_nr_civis_efetivos_licenca_dl10 = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="COVID19") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        em_secpes_nr_oficiais_efetivos_licenca_para_ferias = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_sargentos_efetivos_licenca_para_ferias = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_pracas_efetivos_licenca_para_ferias = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_civis_efetivos_licenca_para_ferias = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_efetivos_licenca_para_ferias = em_secpes_nr_oficiais_efetivos_licenca_para_ferias + em_secpes_nr_sargentos_efetivos_licenca_para_ferias + em_secpes_nr_pracas_efetivos_licenca_para_ferias + em_secpes_nr_civis_efetivos_licenca_para_ferias

        em_secpes_nr_oficiais_efetivos_licenca_por_merito = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_sargentos_efetivos_licenca_por_merito = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_pracas_efetivos_licenca_por_merito = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_civis_efetivos_licenca_por_merito = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_efetivos_licenca_por_merito = em_secpes_nr_oficiais_efetivos_licenca_por_merito + em_secpes_nr_sargentos_efetivos_licenca_por_merito + em_secpes_nr_pracas_efetivos_licenca_por_merito + em_secpes_nr_civis_efetivos_licenca_por_merito

        em_secpes_nr_oficiais_efetivos_licenca_junta_medica = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_sargentos_efetivos_licenca_junta_medica = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_pracas_efetivos_licenca_junta_medica = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_civis_efetivos_licenca_junta_medica = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_efetivos_licenca_junta_medica = em_secpes_nr_oficiais_efetivos_licenca_junta_medica + em_secpes_nr_sargentos_efetivos_licenca_junta_medica + em_secpes_nr_pracas_efetivos_licenca_junta_medica + em_secpes_nr_civis_efetivos_licenca_junta_medica

        em_secpes_nr_oficiais_efetivos_licenca_falecimento_familiar = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_sargentos_efetivos_licenca_falecimento_familiar = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_pracas_efetivos_licenca_falecimento_familiar = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_civis_efetivos_licenca_falecimento_familiar = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_efetivos_licenca_falecimento_familiar = em_secpes_nr_oficiais_efetivos_licenca_falecimento_familiar + em_secpes_nr_sargentos_efetivos_licenca_falecimento_familiar + em_secpes_nr_pracas_efetivos_licenca_falecimento_familiar + em_secpes_nr_civis_efetivos_licenca_falecimento_familiar

        em_secpes_nr_oficiais_efetivos_licenca_por_casamento = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_sargentos_efetivos_licenca_por_casamento = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_pracas_efetivos_licenca_por_casamento = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_civis_efetivos_licenca_por_casamento = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_efetivos_licenca_por_casamento = em_secpes_nr_oficiais_efetivos_licenca_por_casamento + em_secpes_nr_sargentos_efetivos_licenca_por_casamento + em_secpes_nr_pracas_efetivos_licenca_por_casamento + em_secpes_nr_civis_efetivos_licenca_por_casamento

        em_secpes_nr_oficiais_efetivos_licenca_registada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_sargentos_efetivos_licenca_registada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_pracas_efetivos_licenca_registada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_civis_efetivos_licenca_registada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_efetivos_licenca_registada = em_secpes_nr_oficiais_efetivos_licenca_registada + em_secpes_nr_sargentos_efetivos_licenca_registada + em_secpes_nr_pracas_efetivos_licenca_registada + em_secpes_nr_civis_efetivos_licenca_registada

        em_secpes_nr_oficiais_efetivos_licenca_protecao_parentalidade = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_sargentos_efetivos_licenca_protecao_parentalidade = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_pracas_efetivos_licenca_protecao_parentalidade = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_civis_efetivos_licenca_protecao_parentalidade = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_efetivos_licenca_protecao_parentalidade = em_secpes_nr_oficiais_efetivos_licenca_protecao_parentalidade + em_secpes_nr_sargentos_efetivos_licenca_protecao_parentalidade + em_secpes_nr_pracas_efetivos_licenca_protecao_parentalidade + em_secpes_nr_civis_efetivos_licenca_protecao_parentalidade

        em_secpes_nr_oficiais_efetivos_licenca_motivo_transferencia = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_sargentos_efetivos_licenca_motivo_transferencia = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_pracas_efetivos_licenca_motivo_transferencia = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_civis_efetivos_licenca_motivo_transferencia = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_efetivos_licenca_motivo_transferencia = em_secpes_nr_oficiais_efetivos_licenca_motivo_transferencia + em_secpes_nr_sargentos_efetivos_licenca_motivo_transferencia + em_secpes_nr_pracas_efetivos_licenca_motivo_transferencia + em_secpes_nr_civis_efetivos_licenca_motivo_transferencia

        em_secpes_nr_oficiais_efetivos_licenca_para_estudos = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_sargentos_efetivos_licenca_para_estudos = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_pracas_efetivos_licenca_para_estudos = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_civis_efetivos_licenca_para_estudos = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_efetivos_licenca_para_estudos = em_secpes_nr_oficiais_efetivos_licenca_para_estudos + em_secpes_nr_sargentos_efetivos_licenca_para_estudos + em_secpes_nr_pracas_efetivos_licenca_para_estudos + em_secpes_nr_civis_efetivos_licenca_para_estudos

        em_secpes_nr_oficiais_efetivos_licenca_especial = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_sargentos_efetivos_licenca_especial = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_pracas_efetivos_licenca_especial = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_civis_efetivos_licenca_especial = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_efetivos_licenca_especial = em_secpes_nr_oficiais_efetivos_licenca_especial + em_secpes_nr_sargentos_efetivos_licenca_especial + em_secpes_nr_pracas_efetivos_licenca_especial + em_secpes_nr_civis_efetivos_licenca_especial

        em_secpes_nr_oficiais_efetivos_licenca_ilimitada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_sargentos_efetivos_licenca_ilimitada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_pracas_efetivos_licenca_ilimitada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_civis_efetivos_licenca_ilimitada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_efetivos_licenca_ilimitada = em_secpes_nr_oficiais_efetivos_licenca_ilimitada + em_secpes_nr_sargentos_efetivos_licenca_ilimitada + em_secpes_nr_pracas_efetivos_licenca_ilimitada + em_secpes_nr_civis_efetivos_licenca_ilimitada

        em_secpes_nr_oficiais_efetivos_licenca_outras = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_sargentos_efetivos_licenca_outras = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_pracas_efetivos_licenca_outras = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_civis_efetivos_licenca_outras = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_efetivos_licenca_outras = em_secpes_nr_oficiais_efetivos_licenca_outras + em_secpes_nr_sargentos_efetivos_licenca_outras + em_secpes_nr_pracas_efetivos_licenca_outras + em_secpes_nr_civis_efetivos_licenca_outras

        em_secpes_nr_efetivos_licenca = em_secpes_nr_efetivos_licenca_para_ferias + em_secpes_nr_efetivos_licenca_por_merito + em_secpes_nr_efetivos_licenca_junta_medica + em_secpes_nr_efetivos_licenca_falecimento_familiar + em_secpes_nr_efetivos_licenca_por_casamento + em_secpes_nr_efetivos_licenca_registada + em_secpes_nr_efetivos_licenca_protecao_parentalidade + em_secpes_nr_efetivos_licenca_motivo_transferencia + em_secpes_nr_efetivos_licenca_para_estudos + em_secpes_nr_efetivos_licenca_especial + em_secpes_nr_efetivos_licenca_ilimitada + em_secpes_nr_efetivos_licenca_outras
        em_secpes_nr_oficiais_efetivos_licenca = em_secpes_nr_oficiais_efetivos_licenca_para_ferias + em_secpes_nr_oficiais_efetivos_licenca_por_merito + em_secpes_nr_oficiais_efetivos_licenca_junta_medica + em_secpes_nr_oficiais_efetivos_licenca_falecimento_familiar + em_secpes_nr_oficiais_efetivos_licenca_por_casamento + em_secpes_nr_oficiais_efetivos_licenca_registada + em_secpes_nr_oficiais_efetivos_licenca_protecao_parentalidade + em_secpes_nr_oficiais_efetivos_licenca_motivo_transferencia + em_secpes_nr_oficiais_efetivos_licenca_para_estudos + em_secpes_nr_oficiais_efetivos_licenca_especial + em_secpes_nr_oficiais_efetivos_licenca_ilimitada + em_secpes_nr_oficiais_efetivos_licenca_outras
        em_secpes_nr_sargentos_efetivos_licenca = em_secpes_nr_sargentos_efetivos_licenca_para_ferias + em_secpes_nr_sargentos_efetivos_licenca_por_merito + em_secpes_nr_sargentos_efetivos_licenca_junta_medica + em_secpes_nr_sargentos_efetivos_licenca_falecimento_familiar + em_secpes_nr_sargentos_efetivos_licenca_por_casamento + em_secpes_nr_sargentos_efetivos_licenca_registada + em_secpes_nr_sargentos_efetivos_licenca_protecao_parentalidade + em_secpes_nr_sargentos_efetivos_licenca_motivo_transferencia + em_secpes_nr_sargentos_efetivos_licenca_para_estudos + em_secpes_nr_sargentos_efetivos_licenca_especial + em_secpes_nr_sargentos_efetivos_licenca_ilimitada + em_secpes_nr_sargentos_efetivos_licenca_outras
        em_secpes_nr_pracas_efetivos_licenca = em_secpes_nr_pracas_efetivos_licenca_para_ferias + em_secpes_nr_pracas_efetivos_licenca_por_merito + em_secpes_nr_pracas_efetivos_licenca_junta_medica + em_secpes_nr_pracas_efetivos_licenca_falecimento_familiar + em_secpes_nr_pracas_efetivos_licenca_por_casamento + em_secpes_nr_pracas_efetivos_licenca_registada + em_secpes_nr_pracas_efetivos_licenca_protecao_parentalidade + em_secpes_nr_pracas_efetivos_licenca_motivo_transferencia + em_secpes_nr_pracas_efetivos_licenca_para_estudos + em_secpes_nr_pracas_efetivos_licenca_especial + em_secpes_nr_pracas_efetivos_licenca_ilimitada + em_secpes_nr_pracas_efetivos_licenca_outras
        em_secpes_nr_civis_efetivos_licenca = em_secpes_nr_civis_efetivos_licenca_para_ferias + em_secpes_nr_civis_efetivos_licenca_por_merito + em_secpes_nr_civis_efetivos_licenca_junta_medica + em_secpes_nr_civis_efetivos_licenca_falecimento_familiar + em_secpes_nr_civis_efetivos_licenca_por_casamento + em_secpes_nr_civis_efetivos_licenca_registada + em_secpes_nr_civis_efetivos_licenca_protecao_parentalidade + em_secpes_nr_civis_efetivos_licenca_motivo_transferencia + em_secpes_nr_civis_efetivos_licenca_para_estudos + em_secpes_nr_civis_efetivos_licenca_especial + em_secpes_nr_civis_efetivos_licenca_ilimitada + em_secpes_nr_civis_efetivos_licenca_outras
    else:

        em_secpes_nr_oficiais_efetivos_licenca_dl10 = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="COVID19") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
             Q(user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        em_secpes_nr_sargentos_efetivos_licenca_dl10 = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="COVID19") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
             Q(user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        em_secpes_nr_pracas_efetivos_licenca_dl10 = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="COVID19") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
             Q(user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        em_secpes_nr_civis_efetivos_licenca_dl10 = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="COVID19") &
             Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & Q(
                        user__pessoa_vinculada_situacao_diaria_individual__transitar=False) &
             Q(user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

        em_secpes_nr_oficiais_efetivos_licenca_para_ferias = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_sargentos_efetivos_licenca_para_ferias = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_pracas_efetivos_licenca_para_ferias = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_civis_efetivos_licenca_para_ferias = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_efetivos_licenca_para_ferias = em_secpes_nr_oficiais_efetivos_licenca_para_ferias + em_secpes_nr_sargentos_efetivos_licenca_para_ferias + em_secpes_nr_pracas_efetivos_licenca_para_ferias + em_secpes_nr_civis_efetivos_licenca_para_ferias

        em_secpes_nr_oficiais_efetivos_licenca_por_merito = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_sargentos_efetivos_licenca_por_merito = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_pracas_efetivos_licenca_por_merito = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_civis_efetivos_licenca_por_merito = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_efetivos_licenca_por_merito = em_secpes_nr_oficiais_efetivos_licenca_por_merito + em_secpes_nr_sargentos_efetivos_licenca_por_merito + em_secpes_nr_pracas_efetivos_licenca_por_merito + em_secpes_nr_civis_efetivos_licenca_por_merito

        em_secpes_nr_oficiais_efetivos_licenca_junta_medica = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_sargentos_efetivos_licenca_junta_medica = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_pracas_efetivos_licenca_junta_medica = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_civis_efetivos_licenca_junta_medica = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_efetivos_licenca_junta_medica = em_secpes_nr_oficiais_efetivos_licenca_junta_medica + em_secpes_nr_sargentos_efetivos_licenca_junta_medica + em_secpes_nr_pracas_efetivos_licenca_junta_medica + em_secpes_nr_civis_efetivos_licenca_junta_medica

        em_secpes_nr_oficiais_efetivos_licenca_falecimento_familiar = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_sargentos_efetivos_licenca_falecimento_familiar = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_pracas_efetivos_licenca_falecimento_familiar = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_civis_efetivos_licenca_falecimento_familiar = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_efetivos_licenca_falecimento_familiar = em_secpes_nr_oficiais_efetivos_licenca_falecimento_familiar + em_secpes_nr_sargentos_efetivos_licenca_falecimento_familiar + em_secpes_nr_pracas_efetivos_licenca_falecimento_familiar + em_secpes_nr_civis_efetivos_licenca_falecimento_familiar

        em_secpes_nr_oficiais_efetivos_licenca_por_casamento = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_sargentos_efetivos_licenca_por_casamento = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_pracas_efetivos_licenca_por_casamento = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_civis_efetivos_licenca_por_casamento = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_efetivos_licenca_por_casamento = em_secpes_nr_oficiais_efetivos_licenca_por_casamento + em_secpes_nr_sargentos_efetivos_licenca_por_casamento + em_secpes_nr_pracas_efetivos_licenca_por_casamento + em_secpes_nr_civis_efetivos_licenca_por_casamento

        em_secpes_nr_oficiais_efetivos_licenca_registada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_sargentos_efetivos_licenca_registada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_pracas_efetivos_licenca_registada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_civis_efetivos_licenca_registada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_efetivos_licenca_registada = em_secpes_nr_oficiais_efetivos_licenca_registada + em_secpes_nr_sargentos_efetivos_licenca_registada + em_secpes_nr_pracas_efetivos_licenca_registada + em_secpes_nr_civis_efetivos_licenca_registada

        em_secpes_nr_oficiais_efetivos_licenca_protecao_parentalidade = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_sargentos_efetivos_licenca_protecao_parentalidade = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_pracas_efetivos_licenca_protecao_parentalidade = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_civis_efetivos_licenca_protecao_parentalidade = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_efetivos_licenca_protecao_parentalidade = em_secpes_nr_oficiais_efetivos_licenca_protecao_parentalidade + em_secpes_nr_sargentos_efetivos_licenca_protecao_parentalidade + em_secpes_nr_pracas_efetivos_licenca_protecao_parentalidade + em_secpes_nr_civis_efetivos_licenca_protecao_parentalidade

        em_secpes_nr_oficiais_efetivos_licenca_motivo_transferencia = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_sargentos_efetivos_licenca_motivo_transferencia = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_pracas_efetivos_licenca_motivo_transferencia = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_civis_efetivos_licenca_motivo_transferencia = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_efetivos_licenca_motivo_transferencia = em_secpes_nr_oficiais_efetivos_licenca_motivo_transferencia + em_secpes_nr_sargentos_efetivos_licenca_motivo_transferencia + em_secpes_nr_pracas_efetivos_licenca_motivo_transferencia + em_secpes_nr_civis_efetivos_licenca_motivo_transferencia

        em_secpes_nr_oficiais_efetivos_licenca_para_estudos = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_sargentos_efetivos_licenca_para_estudos = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_pracas_efetivos_licenca_para_estudos = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_civis_efetivos_licenca_para_estudos = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_efetivos_licenca_para_estudos = em_secpes_nr_oficiais_efetivos_licenca_para_estudos + em_secpes_nr_sargentos_efetivos_licenca_para_estudos + em_secpes_nr_pracas_efetivos_licenca_para_estudos + em_secpes_nr_civis_efetivos_licenca_para_estudos

        em_secpes_nr_oficiais_efetivos_licenca_especial = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_sargentos_efetivos_licenca_especial = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_pracas_efetivos_licenca_especial = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_civis_efetivos_licenca_especial = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_efetivos_licenca_especial = em_secpes_nr_oficiais_efetivos_licenca_especial + em_secpes_nr_sargentos_efetivos_licenca_especial + em_secpes_nr_pracas_efetivos_licenca_especial + em_secpes_nr_civis_efetivos_licenca_especial

        em_secpes_nr_oficiais_efetivos_licenca_ilimitada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_sargentos_efetivos_licenca_ilimitada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_pracas_efetivos_licenca_ilimitada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_civis_efetivos_licenca_ilimitada = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_efetivos_licenca_ilimitada = em_secpes_nr_oficiais_efetivos_licenca_ilimitada + em_secpes_nr_sargentos_efetivos_licenca_ilimitada + em_secpes_nr_pracas_efetivos_licenca_ilimitada + em_secpes_nr_civis_efetivos_licenca_ilimitada

        em_secpes_nr_oficiais_efetivos_licenca_outras = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_sargentos_efetivos_licenca_outras = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_pracas_efetivos_licenca_outras = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_civis_efetivos_licenca_outras = PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

        em_secpes_nr_efetivos_licenca_outras = em_secpes_nr_oficiais_efetivos_licenca_outras + em_secpes_nr_sargentos_efetivos_licenca_outras + em_secpes_nr_pracas_efetivos_licenca_outras + em_secpes_nr_civis_efetivos_licenca_outras

        em_secpes_nr_efetivos_licenca = em_secpes_nr_efetivos_licenca_para_ferias + em_secpes_nr_efetivos_licenca_por_merito + em_secpes_nr_efetivos_licenca_junta_medica + em_secpes_nr_efetivos_licenca_falecimento_familiar + em_secpes_nr_efetivos_licenca_por_casamento + em_secpes_nr_efetivos_licenca_registada + em_secpes_nr_efetivos_licenca_protecao_parentalidade + em_secpes_nr_efetivos_licenca_motivo_transferencia + em_secpes_nr_efetivos_licenca_para_estudos + em_secpes_nr_efetivos_licenca_especial + em_secpes_nr_efetivos_licenca_ilimitada + em_secpes_nr_efetivos_licenca_outras
        em_secpes_nr_oficiais_efetivos_licenca = em_secpes_nr_oficiais_efetivos_licenca_para_ferias + em_secpes_nr_oficiais_efetivos_licenca_por_merito + em_secpes_nr_oficiais_efetivos_licenca_junta_medica + em_secpes_nr_oficiais_efetivos_licenca_falecimento_familiar + em_secpes_nr_oficiais_efetivos_licenca_por_casamento + em_secpes_nr_oficiais_efetivos_licenca_registada + em_secpes_nr_oficiais_efetivos_licenca_protecao_parentalidade + em_secpes_nr_oficiais_efetivos_licenca_motivo_transferencia + em_secpes_nr_oficiais_efetivos_licenca_para_estudos + em_secpes_nr_oficiais_efetivos_licenca_especial + em_secpes_nr_oficiais_efetivos_licenca_ilimitada + em_secpes_nr_oficiais_efetivos_licenca_outras
        em_secpes_nr_sargentos_efetivos_licenca = em_secpes_nr_sargentos_efetivos_licenca_para_ferias + em_secpes_nr_sargentos_efetivos_licenca_por_merito + em_secpes_nr_sargentos_efetivos_licenca_junta_medica + em_secpes_nr_sargentos_efetivos_licenca_falecimento_familiar + em_secpes_nr_sargentos_efetivos_licenca_por_casamento + em_secpes_nr_sargentos_efetivos_licenca_registada + em_secpes_nr_sargentos_efetivos_licenca_protecao_parentalidade + em_secpes_nr_sargentos_efetivos_licenca_motivo_transferencia + em_secpes_nr_sargentos_efetivos_licenca_para_estudos + em_secpes_nr_sargentos_efetivos_licenca_especial + em_secpes_nr_sargentos_efetivos_licenca_ilimitada + em_secpes_nr_sargentos_efetivos_licenca_outras
        em_secpes_nr_pracas_efetivos_licenca = em_secpes_nr_pracas_efetivos_licenca_para_ferias + em_secpes_nr_pracas_efetivos_licenca_por_merito + em_secpes_nr_pracas_efetivos_licenca_junta_medica + em_secpes_nr_pracas_efetivos_licenca_falecimento_familiar + em_secpes_nr_pracas_efetivos_licenca_por_casamento + em_secpes_nr_pracas_efetivos_licenca_registada + em_secpes_nr_pracas_efetivos_licenca_protecao_parentalidade + em_secpes_nr_pracas_efetivos_licenca_motivo_transferencia + em_secpes_nr_pracas_efetivos_licenca_para_estudos + em_secpes_nr_pracas_efetivos_licenca_especial + em_secpes_nr_pracas_efetivos_licenca_ilimitada + em_secpes_nr_pracas_efetivos_licenca_outras
        em_secpes_nr_civis_efetivos_licenca = em_secpes_nr_civis_efetivos_licenca_para_ferias + em_secpes_nr_civis_efetivos_licenca_por_merito + em_secpes_nr_civis_efetivos_licenca_junta_medica + em_secpes_nr_civis_efetivos_licenca_falecimento_familiar + em_secpes_nr_civis_efetivos_licenca_por_casamento + em_secpes_nr_civis_efetivos_licenca_registada + em_secpes_nr_civis_efetivos_licenca_protecao_parentalidade + em_secpes_nr_civis_efetivos_licenca_motivo_transferencia + em_secpes_nr_civis_efetivos_licenca_para_estudos + em_secpes_nr_civis_efetivos_licenca_especial + em_secpes_nr_civis_efetivos_licenca_ilimitada + em_secpes_nr_civis_efetivos_licenca_outras

    em_secpes_nr_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_oficiais_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_sargentos_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_pracas_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_civis_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_efetivos_servico_externo = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Externo") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_oficiais_efetivos_servico_externo = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Externo") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_sargentos_efetivos_servico_externo = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Externo") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_pracas_efetivos_servico_externo = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Externo") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_civis_efetivos_servico_externo = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Externo") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_oficiais_efetivos_servico = em_secpes_nr_oficiais_efetivos_servico_interno + em_secpes_nr_oficiais_efetivos_servico_externo
    em_secpes_nr_sargentos_efetivos_servico = em_secpes_nr_sargentos_efetivos_servico_interno + em_secpes_nr_sargentos_efetivos_servico_externo
    em_secpes_nr_pracas_efetivos_servico = em_secpes_nr_pracas_efetivos_servico_interno + em_secpes_nr_pracas_efetivos_servico_externo
    em_secpes_nr_civis_efetivos_servico = em_secpes_nr_civis_efetivos_servico_interno + em_secpes_nr_civis_efetivos_servico_externo
    em_secpes_nr_efetivos_servico = em_secpes_nr_oficiais_efetivos_servico + em_secpes_nr_sargentos_efetivos_servico + em_secpes_nr_pracas_efetivos_servico + em_secpes_nr_civis_efetivos_servico

    em_secpes_nr_oficiais_efetivos_dispensa = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DI01") |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DI02")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_sargentos_efetivos_dispensa = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DI01") |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DI02")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_pracas_efetivos_dispensa = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DI01") |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DI02")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_civis_efetivos_dispensa = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DI01") |
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DI02")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_efetivos_dispensa = em_secpes_nr_oficiais_efetivos_dispensa + em_secpes_nr_sargentos_efetivos_dispensa + em_secpes_nr_pracas_efetivos_dispensa + em_secpes_nr_civis_efetivos_dispensa

    em_secpes_nr_oficiais_efetivos_diligencia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

    em_secpes_nr_sargentos_efetivos_diligencia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

    em_secpes_nr_pracas_efetivos_diligencia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

    em_secpes_nr_civis_efetivos_diligencia = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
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

    em_secpes_nr_oficiais_efetivos_diligencia_fnd = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_sargentos_efetivos_diligencia_fnd = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_pracas_efetivos_diligencia_fnd = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_civis_efetivos_diligencia_fnd = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_oficiais_efetivos_diligencia_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_sargentos_efetivos_diligencia_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_pracas_efetivos_diligencia_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_civis_efetivos_diligencia_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_oficiais_efetivos_diligencia_outras = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_sargentos_efetivos_diligencia_outras = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_pracas_efetivos_diligencia_outras = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_civis_efetivos_diligencia_outras = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_efetivos_diligencia_fnd = em_secpes_nr_oficiais_efetivos_diligencia_fnd + em_secpes_nr_sargentos_efetivos_diligencia_fnd + em_secpes_nr_pracas_efetivos_diligencia_fnd + em_secpes_nr_civis_efetivos_diligencia_fnd
    em_secpes_nr_efetivos_diligencia_curso_estagio = em_secpes_nr_oficiais_efetivos_diligencia_curso_estagio + em_secpes_nr_sargentos_efetivos_diligencia_curso_estagio + em_secpes_nr_pracas_efetivos_diligencia_curso_estagio + em_secpes_nr_civis_efetivos_diligencia_curso_estagio
    em_secpes_nr_efetivos_diligencia_outras = em_secpes_nr_oficiais_efetivos_diligencia_outras + em_secpes_nr_sargentos_efetivos_diligencia_outras + em_secpes_nr_pracas_efetivos_diligencia_outras + em_secpes_nr_civis_efetivos_diligencia_outras
    em_secpes_nr_efetivos_diligencia = em_secpes_nr_oficiais_efetivos_diligencia + em_secpes_nr_sargentos_efetivos_diligencia + em_secpes_nr_pracas_efetivos_diligencia + em_secpes_nr_civis_efetivos_diligencia

    em_secpes_nr_oficiais_efetivos_guia_marcha = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="GM01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_sargentos_efetivos_guia_marcha = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="GM01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_pracas_efetivos_guia_marcha = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="GM01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_civis_efetivos_guia_marcha = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="GM01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_efetivos_guia_marcha = em_secpes_nr_oficiais_efetivos_guia_marcha + em_secpes_nr_sargentos_efetivos_guia_marcha + em_secpes_nr_pracas_efetivos_guia_marcha + em_secpes_nr_civis_efetivos_guia_marcha

    em_secpes_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_efetivos_curso_estagio = em_secpes_nr_oficiais_efetivos_curso_estagio + em_secpes_nr_sargentos_efetivos_curso_estagio + em_secpes_nr_pracas_efetivos_curso_estagio + em_secpes_nr_civis_efetivos_curso_estagio

    em_secpes_nr_oficiais_efetivos_convalescenca_domicilio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_sargentos_efetivos_convalescenca_domicilio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_pracas_efetivos_convalescenca_domicilio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_civis_efetivos_convalescenca_domicilio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_oficiais_efetivos_convalescenca_unidade = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_sargentos_efetivos_convalescenca_unidade = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_pracas_efetivos_convalescenca_unidade = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_civis_efetivos_convalescenca_unidade = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_efetivos_convalescenca_domicilio = em_secpes_nr_oficiais_efetivos_convalescenca_domicilio + em_secpes_nr_sargentos_efetivos_convalescenca_domicilio + em_secpes_nr_pracas_efetivos_convalescenca_domicilio + em_secpes_nr_civis_efetivos_convalescenca_domicilio
    em_secpes_nr_efetivos_convalescenca_unidade = em_secpes_nr_oficiais_efetivos_convalescenca_unidade + em_secpes_nr_sargentos_efetivos_convalescenca_unidade + em_secpes_nr_pracas_efetivos_convalescenca_unidade + em_secpes_nr_civis_efetivos_convalescenca_unidade
    em_secpes_nr_oficiais_efetivos_convalescenca = em_secpes_nr_oficiais_efetivos_convalescenca_domicilio + em_secpes_nr_oficiais_efetivos_convalescenca_unidade
    em_secpes_nr_sargentos_efetivos_convalescenca = em_secpes_nr_sargentos_efetivos_convalescenca_domicilio + em_secpes_nr_sargentos_efetivos_convalescenca_unidade
    em_secpes_nr_pracas_efetivos_convalescenca = em_secpes_nr_pracas_efetivos_convalescenca_domicilio + em_secpes_nr_pracas_efetivos_convalescenca_unidade
    em_secpes_nr_civis_efetivos_convalescenca = em_secpes_nr_civis_efetivos_convalescenca_domicilio + em_secpes_nr_civis_efetivos_convalescenca_unidade
    em_secpes_nr_efetivos_convalescenca = em_secpes_nr_efetivos_convalescenca_domicilio + em_secpes_nr_efetivos_convalescenca_unidade

    em_secpes_nr_oficiais_efetivos_consulta_externa = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CEX01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_sargentos_efetivos_consulta_externa = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CEX01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_pracas_efetivos_consulta_externa = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CEX01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_civis_efetivos_consulta_externa = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CEX01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_efetivos_consulta_externa = em_secpes_nr_oficiais_efetivos_consulta_externa + em_secpes_nr_sargentos_efetivos_consulta_externa + em_secpes_nr_pracas_efetivos_consulta_externa + em_secpes_nr_civis_efetivos_consulta_externa

    em_secpes_nr_oficiais_efetivos_baixa_hospitalar = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_sargentos_efetivos_baixa_hospitalar = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_pracas_efetivos_baixa_hospitalar = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_civis_efetivos_baixa_hospitalar = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_efetivos_baixa_hospitalar = em_secpes_nr_oficiais_efetivos_baixa_hospitalar + em_secpes_nr_sargentos_efetivos_baixa_hospitalar + em_secpes_nr_pracas_efetivos_baixa_hospitalar + em_secpes_nr_civis_efetivos_baixa_hospitalar

    em_secpes_nr_oficiais_efetivos_cit = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_sargentos_efetivos_cit = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_pracas_efetivos_cit = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_civis_efetivos_cit = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_efetivos_cit = em_secpes_nr_oficiais_efetivos_cit + em_secpes_nr_sargentos_efetivos_cit + em_secpes_nr_pracas_efetivos_cit + em_secpes_nr_civis_efetivos_cit

    em_secpes_nr_oficiais_efetivos_ausente_sl = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="ASL01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_sargentos_efetivos_ausente_sl = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="ASL01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_pracas_efetivos_ausente_sl = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="ASL01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_civis_efetivos_ausente_sl = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="ASL01") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_efetivos_ausente_sl = em_secpes_nr_oficiais_efetivos_ausente_sl + em_secpes_nr_sargentos_efetivos_ausente_sl + em_secpes_nr_pracas_efetivos_ausente_sl + em_secpes_nr_civis_efetivos_ausente_sl

    em_secpes_nr_oficiais_efetivos_preso_detido = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="PRDT") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_sargentos_efetivos_preso_detido = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="PRDT") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_pracas_efetivos_preso_detido = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="PRDT") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_civis_efetivos_preso_detido = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="PRDT") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).count()

    em_secpes_nr_efetivos_preso_detido = em_secpes_nr_oficiais_efetivos_preso_detido + em_secpes_nr_sargentos_efetivos_preso_detido + em_secpes_nr_pracas_efetivos_preso_detido + em_secpes_nr_civis_efetivos_preso_detido

    em_secpes_nr_efetivos_ausentes_oficiais = em_secpes_nr_oficiais_efetivos_servico_externo + em_secpes_nr_oficiais_efetivos_licenca + em_secpes_nr_oficiais_efetivos_dispensa + em_secpes_nr_oficiais_efetivos_diligencia + em_secpes_nr_oficiais_efetivos_guia_marcha + em_secpes_nr_oficiais_efetivos_convalescenca_domicilio + em_secpes_nr_oficiais_efetivos_consulta_externa + em_secpes_nr_oficiais_efetivos_baixa_hospitalar + em_secpes_nr_oficiais_efetivos_cit + em_secpes_nr_oficiais_efetivos_ausente_sl
    em_secpes_nr_efetivos_ausentes_sargentos = em_secpes_nr_sargentos_efetivos_servico_externo + em_secpes_nr_sargentos_efetivos_licenca + em_secpes_nr_sargentos_efetivos_dispensa + em_secpes_nr_sargentos_efetivos_diligencia + em_secpes_nr_sargentos_efetivos_guia_marcha + em_secpes_nr_sargentos_efetivos_convalescenca_domicilio + em_secpes_nr_sargentos_efetivos_consulta_externa + em_secpes_nr_sargentos_efetivos_baixa_hospitalar + em_secpes_nr_sargentos_efetivos_cit + em_secpes_nr_sargentos_efetivos_ausente_sl
    em_secpes_nr_efetivos_ausentes_pracas = em_secpes_nr_pracas_efetivos_servico_externo + em_secpes_nr_pracas_efetivos_licenca + em_secpes_nr_pracas_efetivos_dispensa + em_secpes_nr_pracas_efetivos_diligencia + em_secpes_nr_pracas_efetivos_guia_marcha + em_secpes_nr_pracas_efetivos_convalescenca_domicilio + em_secpes_nr_pracas_efetivos_consulta_externa + em_secpes_nr_pracas_efetivos_baixa_hospitalar + em_secpes_nr_pracas_efetivos_cit + em_secpes_nr_pracas_efetivos_ausente_sl
    em_secpes_nr_efetivos_ausentes_civis = em_secpes_nr_civis_efetivos_servico_externo + em_secpes_nr_civis_efetivos_licenca + em_secpes_nr_civis_efetivos_dispensa + em_secpes_nr_civis_efetivos_diligencia + em_secpes_nr_civis_efetivos_guia_marcha + em_secpes_nr_civis_efetivos_convalescenca_domicilio + em_secpes_nr_civis_efetivos_consulta_externa + em_secpes_nr_civis_efetivos_baixa_hospitalar + em_secpes_nr_civis_efetivos_cit + em_secpes_nr_civis_efetivos_ausente_sl
    em_secpes_nr_efetivos_ausentes = em_secpes_nr_efetivos_ausentes_oficiais + em_secpes_nr_efetivos_ausentes_sargentos + em_secpes_nr_efetivos_ausentes_pracas + em_secpes_nr_efetivos_ausentes_civis

    em_secpes_nr_efetivos_presentes = em_secpes_nr_efetivos - em_secpes_nr_efetivos_ausentes
    em_secpes_nr_oficiais_efetivos_presentes = em_secpes_nr_oficiais_efetivos - em_secpes_nr_efetivos_ausentes_oficiais
    em_secpes_nr_sargentos_efetivos_presentes = em_secpes_nr_sargentos_efetivos - em_secpes_nr_efetivos_ausentes_sargentos
    em_secpes_nr_pracas_efetivos_presentes = em_secpes_nr_pracas_efetivos - em_secpes_nr_efetivos_ausentes_pracas
    em_secpes_nr_civis_efetivos_presentes = em_secpes_nr_civis_efetivos - em_secpes_nr_efetivos_ausentes_civis

    em_secpes_nr_efetivos_presentes_disponiveis = em_secpes_nr_efetivos_presentes - em_secpes_nr_efetivos_preso_detido - em_secpes_nr_efetivos_convalescenca_unidade - em_secpes_nr_efetivos_curso_estagio - em_secpes_nr_efetivos_servico_interno
    em_secpes_nr_oficiais_efetivos_presentes_disponiveis = em_secpes_nr_oficiais_efetivos_presentes - em_secpes_nr_oficiais_efetivos_preso_detido - em_secpes_nr_oficiais_efetivos_convalescenca_unidade - em_secpes_nr_oficiais_efetivos_curso_estagio - em_secpes_nr_oficiais_efetivos_servico_interno
    em_secpes_nr_sargentos_efetivos_presentes_disponiveis = em_secpes_nr_sargentos_efetivos_presentes - em_secpes_nr_sargentos_efetivos_preso_detido - em_secpes_nr_sargentos_efetivos_convalescenca_unidade - em_secpes_nr_sargentos_efetivos_curso_estagio - em_secpes_nr_sargentos_efetivos_servico_interno
    em_secpes_nr_pracas_efetivos_presentes_disponiveis = em_secpes_nr_pracas_efetivos_presentes - em_secpes_nr_pracas_efetivos_preso_detido - em_secpes_nr_pracas_efetivos_convalescenca_unidade - em_secpes_nr_pracas_efetivos_curso_estagio - em_secpes_nr_pracas_efetivos_servico_interno
    em_secpes_nr_civis_efetivos_presentes_disponiveis = em_secpes_nr_civis_efetivos_presentes - em_secpes_nr_civis_efetivos_preso_detido - em_secpes_nr_civis_efetivos_convalescenca_unidade - em_secpes_nr_civis_efetivos_curso_estagio - em_secpes_nr_civis_efetivos_servico_interno

    em_secpes_nr_efetivos_presentes_indisponiveis = em_secpes_nr_efetivos_preso_detido + em_secpes_nr_efetivos_convalescenca_unidade + em_secpes_nr_efetivos_curso_estagio + em_secpes_nr_efetivos_servico_interno
    em_secpes_nr_oficiais_efetivos_presentes_indisponiveis = em_secpes_nr_oficiais_efetivos_preso_detido + em_secpes_nr_oficiais_efetivos_convalescenca_unidade + em_secpes_nr_oficiais_efetivos_curso_estagio + em_secpes_nr_oficiais_efetivos_servico_interno
    em_secpes_nr_sargentos_efetivos_presentes_indisponiveis = em_secpes_nr_sargentos_efetivos_preso_detido + em_secpes_nr_sargentos_efetivos_convalescenca_unidade + em_secpes_nr_sargentos_efetivos_curso_estagio + em_secpes_nr_sargentos_efetivos_servico_interno
    em_secpes_nr_pracas_efetivos_presentes_indisponiveis = em_secpes_nr_pracas_efetivos_preso_detido + em_secpes_nr_pracas_efetivos_convalescenca_unidade + em_secpes_nr_pracas_efetivos_curso_estagio + em_secpes_nr_pracas_efetivos_servico_interno
    em_secpes_nr_civis_efetivos_presentes_indisponiveis = em_secpes_nr_civis_efetivos_preso_detido + em_secpes_nr_civis_efetivos_convalescenca_unidade + em_secpes_nr_civis_efetivos_curso_estagio + em_secpes_nr_civis_efetivos_servico_interno

    em_secpes_nr_oficiais_efetivos_diligencia_guias_marcha = em_secpes_nr_oficiais_efetivos_diligencia + em_secpes_nr_oficiais_efetivos_guia_marcha
    em_secpes_nr_oficiais_efetivos_doentes_convalescentes = em_secpes_nr_oficiais_efetivos_convalescenca + em_secpes_nr_oficiais_efetivos_baixa_hospitalar + em_secpes_nr_oficiais_efetivos_cit

    context = {
        'em_secpes_nr_oficiais_efetivos_licenca_dl10': em_secpes_nr_oficiais_efetivos_licenca_dl10,
        'em_secpes_nr_oficiais_efetivos_diligencia_guias_marcha': em_secpes_nr_oficiais_efetivos_diligencia_guias_marcha,
        'em_secpes_nr_oficiais_efetivos_doentes_convalescentes': em_secpes_nr_oficiais_efetivos_doentes_convalescentes,

        'em_secpes_nr_sargentos_efetivos_licenca_dl10': em_secpes_nr_sargentos_efetivos_licenca_dl10,

        'em_secpes_nr_pracas_efetivos_licenca_dl10': em_secpes_nr_pracas_efetivos_licenca_dl10,

        'em_secpes_nr_civis_efetivos_licenca_dl10': em_secpes_nr_civis_efetivos_licenca_dl10,

        'hoje': hoje,
        'user': user,
        'data_convertida': data_convertida,
        'pessoas_vinculadas': pessoas_vinculadas,
        'aniversariantes': aniversariantes,
        "gestao_contratual": gestao_contratual,
        "previsao": previsao,
        "feriados_anuais": feriados_anuais,
        "sem_gestao_contratual_check": sem_gestao_contratual_check,

        "em_secpes_nr_efetivos": em_secpes_nr_efetivos,
        "em_secpes_nr_efetivos_organicos": em_secpes_nr_efetivos_organicos,
        "em_secpes_nr_efetivos_nao_organicos": em_secpes_nr_efetivos_nao_organicos,
        "em_secpes_nr_efetivos_adidos": em_secpes_nr_efetivos_adidos,
        "em_secpes_nr_efetivos_presentes": em_secpes_nr_efetivos_presentes,
        "em_secpes_nr_efetivos_presentes_disponiveis": em_secpes_nr_efetivos_presentes_disponiveis,
        "em_secpes_nr_efetivos_presentes_indisponiveis": em_secpes_nr_efetivos_presentes_indisponiveis,
        "em_secpes_nr_efetivos_ausentes": em_secpes_nr_efetivos_ausentes,
        "em_secpes_nr_efetivos_ausentes_oficiais": em_secpes_nr_efetivos_ausentes_oficiais,
        "em_secpes_nr_efetivos_ausentes_sargentos": em_secpes_nr_efetivos_ausentes_sargentos,
        "em_secpes_nr_efetivos_ausentes_pracas": em_secpes_nr_efetivos_ausentes_pracas,
        "em_secpes_nr_efetivos_ausentes_civis": em_secpes_nr_efetivos_ausentes_civis,
        "em_secpes_nr_oficiais_efetivos": em_secpes_nr_oficiais_efetivos,
        "em_secpes_nr_oficiais_efetivos_organicos": em_secpes_nr_oficiais_efetivos_organicos,
        "em_secpes_nr_oficiais_efetivos_nao_organicos": em_secpes_nr_oficiais_efetivos_nao_organicos,
        "em_secpes_nr_oficiais_efetivos_adidos": em_secpes_nr_oficiais_efetivos_adidos,
        "em_secpes_nr_oficiais_efetivos_presentes": em_secpes_nr_oficiais_efetivos_presentes,
        "em_secpes_nr_oficiais_efetivos_presentes_disponiveis": em_secpes_nr_oficiais_efetivos_presentes_disponiveis,
        "em_secpes_nr_oficiais_efetivos_presentes_indisponiveis": em_secpes_nr_oficiais_efetivos_presentes_indisponiveis,
        "em_secpes_nr_sargentos_efetivos": em_secpes_nr_sargentos_efetivos,
        "em_secpes_nr_sargentos_efetivos_organicos": em_secpes_nr_sargentos_efetivos_organicos,
        "em_secpes_nr_sargentos_efetivos_nao_organicos": em_secpes_nr_sargentos_efetivos_nao_organicos,
        "em_secpes_nr_sargentos_efetivos_adidos": em_secpes_nr_sargentos_efetivos_adidos,
        "em_secpes_nr_sargentos_efetivos_presentes": em_secpes_nr_sargentos_efetivos_presentes,
        "em_secpes_nr_sargentos_efetivos_presentes_disponiveis": em_secpes_nr_sargentos_efetivos_presentes_disponiveis,
        "em_secpes_nr_sargentos_efetivos_presentes_indisponiveis": em_secpes_nr_sargentos_efetivos_presentes_indisponiveis,
        "em_secpes_nr_pracas_efetivos": em_secpes_nr_pracas_efetivos,
        "em_secpes_nr_pracas_efetivos_organicos": em_secpes_nr_pracas_efetivos_organicos,
        "em_secpes_nr_pracas_efetivos_nao_organicos": em_secpes_nr_pracas_efetivos_nao_organicos,
        "em_secpes_nr_pracas_efetivos_adidos": em_secpes_nr_pracas_efetivos_adidos,
        "em_secpes_nr_pracas_efetivos_presentes": em_secpes_nr_pracas_efetivos_presentes,
        "em_secpes_nr_pracas_efetivos_presentes_disponiveis": em_secpes_nr_pracas_efetivos_presentes_disponiveis,
        "em_secpes_nr_pracas_efetivos_presentes_indisponiveis": em_secpes_nr_pracas_efetivos_presentes_indisponiveis,
        "em_secpes_nr_civis_efetivos": em_secpes_nr_civis_efetivos,
        "em_secpes_nr_civis_efetivos_organicos": em_secpes_nr_civis_efetivos_organicos,
        "em_secpes_nr_civis_efetivos_nao_organicos": em_secpes_nr_civis_efetivos_nao_organicos,
        "em_secpes_nr_civis_efetivos_adidos": em_secpes_nr_civis_efetivos_adidos,
        "em_secpes_nr_civis_efetivos_presentes": em_secpes_nr_civis_efetivos_presentes,
        "em_secpes_nr_civis_efetivos_presentes_disponiveis": em_secpes_nr_civis_efetivos_presentes_disponiveis,
        "em_secpes_nr_civis_efetivos_presentes_indisponiveis": em_secpes_nr_civis_efetivos_presentes_indisponiveis,
        "em_secpes_nr_efetivos_servico": em_secpes_nr_efetivos_servico,
        "em_secpes_nr_oficiais_efetivos_servico": em_secpes_nr_oficiais_efetivos_servico,
        "em_secpes_nr_sargentos_efetivos_servico": em_secpes_nr_sargentos_efetivos_servico,
        "em_secpes_nr_pracas_efetivos_servico": em_secpes_nr_pracas_efetivos_servico,
        "em_secpes_nr_civis_efetivos_servico": em_secpes_nr_civis_efetivos_servico,
        "em_secpes_nr_efetivos_servico_interno": em_secpes_nr_efetivos_servico_interno,
        "em_secpes_nr_oficiais_efetivos_servico_interno": em_secpes_nr_oficiais_efetivos_servico_interno,
        "em_secpes_nr_sargentos_efetivos_servico_interno": em_secpes_nr_sargentos_efetivos_servico_interno,
        "em_secpes_nr_pracas_efetivos_servico_interno": em_secpes_nr_pracas_efetivos_servico_interno,
        "em_secpes_nr_civis_efetivos_servico_interno": em_secpes_nr_civis_efetivos_servico_interno,
        "em_secpes_nr_efetivos_servico_externo": em_secpes_nr_efetivos_servico_externo,
        "em_secpes_nr_oficiais_efetivos_servico_externo": em_secpes_nr_oficiais_efetivos_servico_externo,
        "em_secpes_nr_sargentos_efetivos_servico_externo": em_secpes_nr_sargentos_efetivos_servico_externo,
        "em_secpes_nr_pracas_efetivos_servico_externo": em_secpes_nr_pracas_efetivos_servico_externo,
        "em_secpes_nr_civis_efetivos_servico_externo": em_secpes_nr_civis_efetivos_servico_externo,
        "em_secpes_nr_efetivos_licenca": em_secpes_nr_efetivos_licenca,
        "em_secpes_nr_oficiais_efetivos_licenca": em_secpes_nr_oficiais_efetivos_licenca,
        "em_secpes_nr_sargentos_efetivos_licenca": em_secpes_nr_sargentos_efetivos_licenca,
        "em_secpes_nr_pracas_efetivos_licenca": em_secpes_nr_pracas_efetivos_licenca,
        "em_secpes_nr_civis_efetivos_licenca": em_secpes_nr_civis_efetivos_licenca,
        "em_secpes_nr_efetivos_licenca_para_ferias": em_secpes_nr_efetivos_licenca_para_ferias,
        "em_secpes_nr_oficiais_efetivos_licenca_para_ferias": em_secpes_nr_oficiais_efetivos_licenca_para_ferias,
        "em_secpes_nr_sargentos_efetivos_licenca_para_ferias": em_secpes_nr_sargentos_efetivos_licenca_para_ferias,
        "em_secpes_nr_pracas_efetivos_licenca_para_ferias": em_secpes_nr_pracas_efetivos_licenca_para_ferias,
        "em_secpes_nr_civis_efetivos_licenca_para_ferias": em_secpes_nr_civis_efetivos_licenca_para_ferias,
        "em_secpes_nr_efetivos_licenca_por_merito": em_secpes_nr_efetivos_licenca_por_merito,
        "em_secpes_nr_oficiais_efetivos_licenca_por_merito": em_secpes_nr_oficiais_efetivos_licenca_por_merito,
        "em_secpes_nr_sargentos_efetivos_licenca_por_merito": em_secpes_nr_sargentos_efetivos_licenca_por_merito,
        "em_secpes_nr_pracas_efetivos_licenca_por_merito": em_secpes_nr_pracas_efetivos_licenca_por_merito,
        "em_secpes_nr_civis_efetivos_licenca_por_merito": em_secpes_nr_civis_efetivos_licenca_por_merito,
        "em_secpes_nr_efetivos_licenca_junta_medica": em_secpes_nr_efetivos_licenca_junta_medica,
        "em_secpes_nr_oficiais_efetivos_licenca_junta_medica": em_secpes_nr_oficiais_efetivos_licenca_junta_medica,
        "em_secpes_nr_sargentos_efetivos_licenca_junta_medica": em_secpes_nr_sargentos_efetivos_licenca_junta_medica,
        "em_secpes_nr_pracas_efetivos_licenca_junta_medica": em_secpes_nr_pracas_efetivos_licenca_junta_medica,
        "em_secpes_nr_civis_efetivos_licenca_junta_medica": em_secpes_nr_civis_efetivos_licenca_junta_medica,
        "em_secpes_nr_efetivos_licenca_falecimento_familiar": em_secpes_nr_efetivos_licenca_falecimento_familiar,
        "em_secpes_nr_oficiais_efetivos_licenca_falecimento_familiar": em_secpes_nr_oficiais_efetivos_licenca_falecimento_familiar,
        "em_secpes_nr_sargentos_efetivos_licenca_falecimento_familiar": em_secpes_nr_sargentos_efetivos_licenca_falecimento_familiar,
        "em_secpes_nr_pracas_efetivos_licenca_falecimento_familiar": em_secpes_nr_pracas_efetivos_licenca_falecimento_familiar,
        "em_secpes_nr_civis_efetivos_licenca_falecimento_familiar": em_secpes_nr_civis_efetivos_licenca_falecimento_familiar,
        "em_secpes_nr_efetivos_licenca_por_casamento": em_secpes_nr_efetivos_licenca_por_casamento,
        "em_secpes_nr_oficiais_efetivos_licenca_por_casamento": em_secpes_nr_oficiais_efetivos_licenca_por_casamento,
        "em_secpes_nr_sargentos_efetivos_licenca_por_casamento": em_secpes_nr_sargentos_efetivos_licenca_por_casamento,
        "em_secpes_nr_pracas_efetivos_licenca_por_casamento": em_secpes_nr_pracas_efetivos_licenca_por_casamento,
        "em_secpes_nr_civis_efetivos_licenca_por_casamento": em_secpes_nr_civis_efetivos_licenca_por_casamento,
        "em_secpes_nr_efetivos_licenca_registada": em_secpes_nr_efetivos_licenca_registada,
        "em_secpes_nr_oficiais_efetivos_licenca_registada": em_secpes_nr_oficiais_efetivos_licenca_registada,
        "em_secpes_nr_sargentos_efetivos_licenca_registada": em_secpes_nr_sargentos_efetivos_licenca_registada,
        "em_secpes_nr_pracas_efetivos_licenca_registada": em_secpes_nr_pracas_efetivos_licenca_registada,
        "em_secpes_nr_civis_efetivos_licenca_registada": em_secpes_nr_civis_efetivos_licenca_registada,
        "em_secpes_nr_efetivos_licenca_protecao_parentalidade": em_secpes_nr_efetivos_licenca_protecao_parentalidade,
        "em_secpes_nr_oficiais_efetivos_licenca_protecao_parentalidade": em_secpes_nr_oficiais_efetivos_licenca_protecao_parentalidade,
        "em_secpes_nr_sargentos_efetivos_licenca_protecao_parentalidade": em_secpes_nr_sargentos_efetivos_licenca_protecao_parentalidade,
        "em_secpes_nr_pracas_efetivos_licenca_protecao_parentalidade": em_secpes_nr_pracas_efetivos_licenca_protecao_parentalidade,
        "em_secpes_nr_civis_efetivos_licenca_protecao_parentalidade": em_secpes_nr_civis_efetivos_licenca_protecao_parentalidade,
        "em_secpes_nr_efetivos_licenca_motivo_transferencia": em_secpes_nr_efetivos_licenca_motivo_transferencia,
        "em_secpes_nr_oficiais_efetivos_licenca_motivo_transferencia": em_secpes_nr_oficiais_efetivos_licenca_motivo_transferencia,
        "em_secpes_nr_sargentos_efetivos_licenca_motivo_transferencia": em_secpes_nr_sargentos_efetivos_licenca_motivo_transferencia,
        "em_secpes_nr_pracas_efetivos_licenca_motivo_transferencia": em_secpes_nr_pracas_efetivos_licenca_motivo_transferencia,
        "em_secpes_nr_civis_efetivos_licenca_motivo_transferencia": em_secpes_nr_civis_efetivos_licenca_motivo_transferencia,
        "em_secpes_nr_efetivos_licenca_para_estudos": em_secpes_nr_efetivos_licenca_para_estudos,
        "em_secpes_nr_oficiais_efetivos_licenca_para_estudos": em_secpes_nr_oficiais_efetivos_licenca_para_estudos,
        "em_secpes_nr_sargentos_efetivos_licenca_para_estudos": em_secpes_nr_sargentos_efetivos_licenca_para_estudos,
        "em_secpes_nr_pracas_efetivos_licenca_para_estudos": em_secpes_nr_pracas_efetivos_licenca_para_estudos,
        "em_secpes_nr_civis_efetivos_licenca_para_estudos": em_secpes_nr_civis_efetivos_licenca_para_estudos,
        "em_secpes_nr_efetivos_licenca_especial": em_secpes_nr_efetivos_licenca_especial,
        "em_secpes_nr_oficiais_efetivos_licenca_especial": em_secpes_nr_oficiais_efetivos_licenca_especial,
        "em_secpes_nr_sargentos_efetivos_licenca_especial": em_secpes_nr_sargentos_efetivos_licenca_especial,
        "em_secpes_nr_pracas_efetivos_licenca_especial": em_secpes_nr_pracas_efetivos_licenca_especial,
        "em_secpes_nr_civis_efetivos_licenca_especial": em_secpes_nr_civis_efetivos_licenca_especial,
        "em_secpes_nr_efetivos_licenca_ilimitada": em_secpes_nr_efetivos_licenca_ilimitada,
        "em_secpes_nr_oficiais_efetivos_licenca_ilimitada": em_secpes_nr_oficiais_efetivos_licenca_ilimitada,
        "em_secpes_nr_sargentos_efetivos_licenca_ilimitada": em_secpes_nr_sargentos_efetivos_licenca_ilimitada,
        "em_secpes_nr_pracas_efetivos_licenca_ilimitada": em_secpes_nr_pracas_efetivos_licenca_ilimitada,
        "em_secpes_nr_civis_efetivos_licenca_ilimitada": em_secpes_nr_civis_efetivos_licenca_ilimitada,
        "em_secpes_nr_efetivos_licenca_outras": em_secpes_nr_efetivos_licenca_outras,
        "em_secpes_nr_oficiais_efetivos_licenca_outras": em_secpes_nr_oficiais_efetivos_licenca_outras,
        "em_secpes_nr_sargentos_efetivos_licenca_outras": em_secpes_nr_sargentos_efetivos_licenca_outras,
        "em_secpes_nr_pracas_efetivos_licenca_outras": em_secpes_nr_pracas_efetivos_licenca_outras,
        "em_secpes_nr_civis_efetivos_licenca_outras": em_secpes_nr_civis_efetivos_licenca_outras,
        "em_secpes_nr_efetivos_dispensa": em_secpes_nr_efetivos_dispensa,
        "em_secpes_nr_oficiais_efetivos_dispensa": em_secpes_nr_oficiais_efetivos_dispensa,
        "em_secpes_nr_sargentos_efetivos_dispensa": em_secpes_nr_sargentos_efetivos_dispensa,
        "em_secpes_nr_pracas_efetivos_dispensa": em_secpes_nr_pracas_efetivos_dispensa,
        "em_secpes_nr_civis_efetivos_dispensa": em_secpes_nr_civis_efetivos_dispensa,
        "em_secpes_nr_efetivos_diligencia": em_secpes_nr_efetivos_diligencia,
        "em_secpes_nr_oficiais_efetivos_diligencia": em_secpes_nr_oficiais_efetivos_diligencia,
        "em_secpes_nr_sargentos_efetivos_diligencia": em_secpes_nr_sargentos_efetivos_diligencia,
        "em_secpes_nr_pracas_efetivos_diligencia": em_secpes_nr_pracas_efetivos_diligencia,
        "em_secpes_nr_civis_efetivos_diligencia": em_secpes_nr_civis_efetivos_diligencia,
        "em_secpes_nr_efetivos_diligencia_fnd": em_secpes_nr_efetivos_diligencia_fnd,
        "em_secpes_nr_oficiais_efetivos_diligencia_fnd": em_secpes_nr_oficiais_efetivos_diligencia_fnd,
        "em_secpes_nr_sargentos_efetivos_diligencia_fnd": em_secpes_nr_sargentos_efetivos_diligencia_fnd,
        "em_secpes_nr_pracas_efetivos_diligencia_fnd": em_secpes_nr_pracas_efetivos_diligencia_fnd,
        "em_secpes_nr_civis_efetivos_diligencia_fnd": em_secpes_nr_civis_efetivos_diligencia_fnd,
        "em_secpes_nr_efetivos_diligencia_curso_estagio": em_secpes_nr_efetivos_diligencia_curso_estagio,
        "em_secpes_nr_oficiais_efetivos_diligencia_curso_estagio": em_secpes_nr_oficiais_efetivos_diligencia_curso_estagio,
        "em_secpes_nr_sargentos_efetivos_diligencia_curso_estagio": em_secpes_nr_sargentos_efetivos_diligencia_curso_estagio,
        "em_secpes_nr_pracas_efetivos_diligencia_curso_estagio": em_secpes_nr_pracas_efetivos_diligencia_curso_estagio,
        "em_secpes_nr_civis_efetivos_diligencia_curso_estagio": em_secpes_nr_civis_efetivos_diligencia_curso_estagio,
        "em_secpes_nr_efetivos_diligencia_outras": em_secpes_nr_efetivos_diligencia_outras,
        "em_secpes_nr_oficiais_efetivos_diligencia_outras": em_secpes_nr_oficiais_efetivos_diligencia_outras,
        "em_secpes_nr_sargentos_efetivos_diligencia_outras": em_secpes_nr_sargentos_efetivos_diligencia_outras,
        "em_secpes_nr_pracas_efetivos_diligencia_outras": em_secpes_nr_pracas_efetivos_diligencia_outras,
        "em_secpes_nr_civis_efetivos_diligencia_outras": em_secpes_nr_civis_efetivos_diligencia_outras,
        "em_secpes_nr_efetivos_guia_marcha": em_secpes_nr_efetivos_guia_marcha,
        "em_secpes_nr_oficiais_efetivos_guia_marcha": em_secpes_nr_oficiais_efetivos_guia_marcha,
        "em_secpes_nr_sargentos_efetivos_guia_marcha": em_secpes_nr_sargentos_efetivos_guia_marcha,
        "em_secpes_nr_pracas_efetivos_guia_marcha": em_secpes_nr_pracas_efetivos_guia_marcha,
        "em_secpes_nr_civis_efetivos_guia_marcha": em_secpes_nr_civis_efetivos_guia_marcha,
        "em_secpes_nr_efetivos_curso_estagio": em_secpes_nr_efetivos_curso_estagio,
        "em_secpes_nr_oficiais_efetivos_curso_estagio": em_secpes_nr_oficiais_efetivos_curso_estagio,
        "em_secpes_nr_sargentos_efetivos_curso_estagio": em_secpes_nr_sargentos_efetivos_curso_estagio,
        "em_secpes_nr_pracas_efetivos_curso_estagio": em_secpes_nr_pracas_efetivos_curso_estagio,
        "em_secpes_nr_civis_efetivos_curso_estagio": em_secpes_nr_civis_efetivos_curso_estagio,
        "em_secpes_nr_efetivos_convalescenca": em_secpes_nr_efetivos_convalescenca,
        "em_secpes_nr_oficiais_efetivos_convalescenca": em_secpes_nr_oficiais_efetivos_convalescenca,
        "em_secpes_nr_sargentos_efetivos_convalescenca": em_secpes_nr_sargentos_efetivos_convalescenca,
        "em_secpes_nr_pracas_efetivos_convalescenca": em_secpes_nr_pracas_efetivos_convalescenca,
        "em_secpes_nr_civis_efetivos_convalescenca": em_secpes_nr_civis_efetivos_convalescenca,
        "em_secpes_nr_efetivos_convalescenca_domicilio": em_secpes_nr_efetivos_convalescenca_domicilio,
        "em_secpes_nr_oficiais_efetivos_convalescenca_domicilio": em_secpes_nr_oficiais_efetivos_convalescenca_domicilio,
        "em_secpes_nr_sargentos_efetivos_convalescenca_domicilio": em_secpes_nr_sargentos_efetivos_convalescenca_domicilio,
        "em_secpes_nr_pracas_efetivos_convalescenca_domicilio": em_secpes_nr_pracas_efetivos_convalescenca_domicilio,
        "em_secpes_nr_civis_efetivos_convalescenca_domicilio": em_secpes_nr_civis_efetivos_convalescenca_domicilio,
        "em_secpes_nr_efetivos_convalescenca_unidade": em_secpes_nr_efetivos_convalescenca_unidade,
        "em_secpes_nr_oficiais_efetivos_convalescenca_unidade": em_secpes_nr_oficiais_efetivos_convalescenca_unidade,
        "em_secpes_nr_sargentos_efetivos_convalescenca_unidade": em_secpes_nr_sargentos_efetivos_convalescenca_unidade,
        "em_secpes_nr_pracas_efetivos_convalescenca_unidade": em_secpes_nr_pracas_efetivos_convalescenca_unidade,
        "em_secpes_nr_civis_efetivos_convalescenca_unidade": em_secpes_nr_civis_efetivos_convalescenca_unidade,
        "em_secpes_nr_efetivos_consulta_externa": em_secpes_nr_efetivos_consulta_externa,
        "em_secpes_nr_oficiais_efetivos_consulta_externa": em_secpes_nr_oficiais_efetivos_consulta_externa,
        "em_secpes_nr_sargentos_efetivos_consulta_externa": em_secpes_nr_sargentos_efetivos_consulta_externa,
        "em_secpes_nr_pracas_efetivos_consulta_externa": em_secpes_nr_pracas_efetivos_consulta_externa,
        "em_secpes_nr_civis_efetivos_consulta_externa": em_secpes_nr_civis_efetivos_consulta_externa,
        "em_secpes_nr_efetivos_baixa_hospitalar": em_secpes_nr_efetivos_baixa_hospitalar,
        "em_secpes_nr_oficiais_efetivos_baixa_hospitalar": em_secpes_nr_oficiais_efetivos_baixa_hospitalar,
        "em_secpes_nr_sargentos_efetivos_baixa_hospitalar": em_secpes_nr_sargentos_efetivos_baixa_hospitalar,
        "em_secpes_nr_pracas_efetivos_baixa_hospitalar": em_secpes_nr_pracas_efetivos_baixa_hospitalar,
        "em_secpes_nr_civis_efetivos_baixa_hospitalar": em_secpes_nr_civis_efetivos_baixa_hospitalar,
        "em_secpes_nr_efetivos_cit": em_secpes_nr_efetivos_cit,
        "em_secpes_nr_oficiais_efetivos_cit": em_secpes_nr_oficiais_efetivos_cit,
        "em_secpes_nr_sargentos_efetivos_cit": em_secpes_nr_sargentos_efetivos_cit,
        "em_secpes_nr_pracas_efetivos_cit": em_secpes_nr_pracas_efetivos_cit,
        "em_secpes_nr_civis_efetivos_cit": em_secpes_nr_civis_efetivos_cit,
        "em_secpes_nr_efetivos_ausente_sl": em_secpes_nr_efetivos_ausente_sl,
        "em_secpes_nr_oficiais_efetivos_ausente_sl": em_secpes_nr_oficiais_efetivos_ausente_sl,
        "em_secpes_nr_sargentos_efetivos_ausente_sl": em_secpes_nr_sargentos_efetivos_ausente_sl,
        "em_secpes_nr_pracas_efetivos_ausente_sl": em_secpes_nr_pracas_efetivos_ausente_sl,
        "em_secpes_nr_civis_efetivos_ausente_sl": em_secpes_nr_civis_efetivos_ausente_sl,
        "em_secpes_nr_efetivos_preso_detido": em_secpes_nr_efetivos_preso_detido,
        "em_secpes_nr_oficiais_efetivos_preso_detido": em_secpes_nr_oficiais_efetivos_preso_detido,
        "em_secpes_nr_sargentos_efetivos_preso_detido": em_secpes_nr_sargentos_efetivos_preso_detido,
        "em_secpes_nr_pracas_efetivos_preso_detido": em_secpes_nr_pracas_efetivos_preso_detido,
        "em_secpes_nr_civis_efetivos_preso_detido": em_secpes_nr_civis_efetivos_preso_detido,

        "sem_subunidade": sem_subunidade,
    }

    return render(request, 'gestao/em/secpes/pessoal/situacoes_diarias/sitrep/sitrep.html', context)
