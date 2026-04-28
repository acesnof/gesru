from django.contrib import messages
from django.http import HttpResponseRedirect
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from django.contrib.auth import update_session_auth_hash
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import user_passes_test, login_required
from modulos.gestao.decorators import *


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_pameex, login_url='/acesso_negado/')
def pesquisas_pameex(request):

    return render(request, 'gestao/pesquisas/pameex/index.html')


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_pameex, login_url='/acesso_negado/')
def pesquisas_pameex_empenhamento_diario(request):
    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()

    nominal_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex = total_pameex_oficiais + total_pameex_sargentos + total_pameex_pracas

    # CCS #

    nominal_ccs_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ccs_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ccs_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ccs_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ccs_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ccs_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ccs_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ccs_pameex = total_ccs_pameex_oficiais + total_ccs_pameex_sargentos + total_ccs_pameex_pracas

    # CompGE #

    nominal_compge_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_compge_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_compge_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_compge_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_compge_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_compge_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_compge_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_compge_pameex = total_compge_pameex_oficiais + total_compge_pameex_sargentos + total_compge_pameex_pracas

    # BTm #

    nominal_btm_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | 
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_btm_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | 
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | 
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_btm_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | 
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | 
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_btm_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_pameex = total_btm_pameex_oficiais + total_btm_pameex_sargentos + total_btm_pameex_pracas

    # CCS/BTm #

    nominal_btm_ccs_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_ccs_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_btm_ccs_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_ccs_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_btm_ccs_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_ccs_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_btm_ccs_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_ccs_pameex = total_btm_ccs_pameex_oficiais + total_btm_ccs_pameex_sargentos + total_btm_ccs_pameex_pracas

    # CTm #

    nominal_ctm_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctm_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ctm_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctm_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ctm_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctm_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ctm_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctm_pameex = total_ctm_pameex_oficiais + total_ctm_pameex_sargentos + total_ctm_pameex_pracas

    # CTmAp #

    nominal_ctmap_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctmap_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ctmap_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctmap_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ctmap_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctmap_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ctmap_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctmap_pameex = total_ctmap_pameex_oficiais + total_ctmap_pameex_sargentos + total_ctmap_pameex_pracas

    # ANEPC #

    nominal_pameex_anepc = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        (Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") |
         Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão"))).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") | 
         Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        (Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") |
         Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão"))).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") | 
         Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        (Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") |
         Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão"))).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") | 
         Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        (Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") |
         Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão"))).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc = total_pameex_anepc_oficiais + total_pameex_anepc_sargentos + total_pameex_anepc_pracas

    # ANEPC - Pelotão #

    nominal_pameex_anepc_pelotao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_pelotao_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_pelotao_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_pelotao_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_pelotao_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_pelotao_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_pelotao_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_pelotao = total_pameex_anepc_pelotao_oficiais + total_pameex_anepc_pelotao_sargentos + total_pameex_anepc_pelotao_pracas

    # ANEPC - Patrulha #

    nominal_pameex_anepc_patrulha = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_patrulha_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_patrulha_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_patrulha_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_patrulha_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_patrulha_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_patrulha_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_patrulha = total_pameex_anepc_patrulha_oficiais + total_pameex_anepc_patrulha_sargentos + total_pameex_anepc_patrulha_pracas

    # ICNF #

    nominal_pameex_icnf = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf = total_pameex_icnf_oficiais + total_pameex_icnf_sargentos + total_pameex_icnf_pracas

    # ICNF - Vila Real #

    nominal_pameex_icnf_vila_real = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Vila Real")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_vila_real_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_local__nome_concelho="Vila Real") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_vila_real_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Vila Real")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_vila_real_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_local__nome_concelho="Vila Real") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_vila_real_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Vila Real")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_vila_real_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_local__nome_concelho="Vila Real") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_vila_real_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Vila Real")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_vila_real = total_pameex_icnf_vila_real_oficiais + total_pameex_icnf_vila_real_sargentos + total_pameex_icnf_vila_real_pracas

    # ICNF - Viana do Castelo #

    nominal_pameex_icnf_viana_castelo = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Viana do Castelo")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_viana_castelo_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_local__nome_concelho="Viana do Castelo") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_viana_castelo_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Viana do Castelo")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_viana_castelo_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_local__nome_concelho="Viana do Castelo") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_viana_castelo_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Viana do Castelo")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_viana_castelo_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_local__nome_concelho="Viana do Castelo") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_viana_castelo_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Viana do Castelo")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_viana_castelo = total_pameex_icnf_viana_castelo_oficiais + total_pameex_icnf_viana_castelo_sargentos + total_pameex_icnf_viana_castelo_pracas



    context = {
        'data': data,
        'data_convertida': data_convertida,
        'hoje': hoje,

        'total_pameex': total_pameex,

        'nominal_pameex': nominal_pameex,

        'total_pameex_oficiais': total_pameex_oficiais,
        'total_pameex_sargentos': total_pameex_sargentos,
        'total_pameex_pracas': total_pameex_pracas,

        'nominal_pameex_oficiais': nominal_pameex_oficiais,
        'nominal_pameex_sargentos': nominal_pameex_sargentos,
        'nominal_pameex_pracas': nominal_pameex_pracas,

        # CCS #

        'total_ccs_pameex': total_ccs_pameex,
        'nominal_ccs_pameex': nominal_ccs_pameex,

        'total_ccs_pameex_oficiais': total_ccs_pameex_oficiais,
        'total_ccs_pameex_sargentos': total_ccs_pameex_sargentos,
        'total_ccs_pameex_pracas': total_ccs_pameex_pracas,

        'nominal_ccs_pameex_oficiais': nominal_ccs_pameex_oficiais,
        'nominal_ccs_pameex_sargentos': nominal_ccs_pameex_sargentos,
        'nominal_ccs_pameex_pracas': nominal_ccs_pameex_pracas,

        # CompGE #

        'total_compge_pameex': total_compge_pameex,
        'nominal_compge_pameex': nominal_compge_pameex,

        'total_compge_pameex_oficiais': total_compge_pameex_oficiais,
        'total_compge_pameex_sargentos': total_compge_pameex_sargentos,
        'total_compge_pameex_pracas': total_compge_pameex_pracas,

        'nominal_compge_pameex_oficiais': nominal_compge_pameex_oficiais,
        'nominal_compge_pameex_sargentos': nominal_compge_pameex_sargentos,
        'nominal_compge_pameex_pracas': nominal_compge_pameex_pracas,

        # BTm #

        'total_btm_pameex': total_btm_pameex,
        'nominal_btm_pameex': nominal_btm_pameex,

        'total_btm_pameex_oficiais': total_btm_pameex_oficiais,
        'total_btm_pameex_sargentos': total_btm_pameex_sargentos,
        'total_btm_pameex_pracas': total_btm_pameex_pracas,

        'nominal_btm_pameex_oficiais': nominal_btm_pameex_oficiais,
        'nominal_btm_pameex_sargentos': nominal_btm_pameex_sargentos,
        'nominal_btm_pameex_pracas': nominal_btm_pameex_pracas,

        # CCS/BTm #

        'total_btm_ccs_pameex': total_btm_ccs_pameex,
        'nominal_btm_ccs_pameex': nominal_btm_ccs_pameex,

        'total_btm_ccs_pameex_oficiais': total_btm_ccs_pameex_oficiais,
        'total_btm_ccs_pameex_sargentos': total_btm_ccs_pameex_sargentos,
        'total_btm_ccs_pameex_pracas': total_btm_ccs_pameex_pracas,

        'nominal_btm_ccs_pameex_oficiais': nominal_btm_ccs_pameex_oficiais,
        'nominal_btm_ccs_pameex_sargentos': nominal_btm_ccs_pameex_sargentos,
        'nominal_btm_ccs_pameex_pracas': nominal_btm_ccs_pameex_pracas,

        # CTm #

        'total_ctm_pameex': total_ctm_pameex,
        'nominal_ctm_pameex': nominal_ctm_pameex,

        'total_ctm_pameex_oficiais': total_ctm_pameex_oficiais,
        'total_ctm_pameex_sargentos': total_ctm_pameex_sargentos,
        'total_ctm_pameex_pracas': total_ctm_pameex_pracas,

        'nominal_ctm_pameex_oficiais': nominal_ctm_pameex_oficiais,
        'nominal_ctm_pameex_sargentos': nominal_ctm_pameex_sargentos,
        'nominal_ctm_pameex_pracas': nominal_ctm_pameex_pracas,

        # CTmAp #

        'total_ctmap_pameex': total_ctmap_pameex,
        'nominal_ctmap_pameex': nominal_ctmap_pameex,

        'total_ctmap_pameex_oficiais': total_ctmap_pameex_oficiais,
        'total_ctmap_pameex_sargentos': total_ctmap_pameex_sargentos,
        'total_ctmap_pameex_pracas': total_ctmap_pameex_pracas,

        'nominal_ctmap_pameex_oficiais': nominal_ctmap_pameex_oficiais,
        'nominal_ctmap_pameex_sargentos': nominal_ctmap_pameex_sargentos,
        'nominal_ctmap_pameex_pracas': nominal_ctmap_pameex_pracas,

        # ANEPC #

        'total_pameex_anepc': total_pameex_anepc,
        'nominal_pameex_anepc': nominal_pameex_anepc,

        'total_pameex_anepc_oficiais': total_pameex_anepc_oficiais,
        'total_pameex_anepc_sargentos': total_pameex_anepc_sargentos,
        'total_pameex_anepc_pracas': total_pameex_anepc_pracas,

        'nominal_pameex_anepc_oficiais': nominal_pameex_anepc_oficiais,
        'nominal_pameex_anepc_sargentos': nominal_pameex_anepc_sargentos,
        'nominal_pameex_anepc_pracas': nominal_pameex_anepc_pracas,

        # ANEPC - Pelotão #

        'total_pameex_anepc_pelotao': total_pameex_anepc_pelotao,
        'nominal_pameex_anepc_pelotao': nominal_pameex_anepc_pelotao,

        'total_pameex_anepc_pelotao_oficiais': total_pameex_anepc_pelotao_oficiais,
        'total_pameex_anepc_pelotao_sargentos': total_pameex_anepc_pelotao_sargentos,
        'total_pameex_anepc_pelotao_pracas': total_pameex_anepc_pelotao_pracas,

        'nominal_pameex_anepc_pelotao_oficiais': nominal_pameex_anepc_pelotao_oficiais,
        'nominal_pameex_anepc_pelotao_sargentos': nominal_pameex_anepc_pelotao_sargentos,
        'nominal_pameex_anepc_pelotao_pracas': nominal_pameex_anepc_pelotao_pracas,

        # ANEPC - Patrulha #

        'total_pameex_anepc_patrulha': total_pameex_anepc_patrulha,

        'total_pameex_anepc_patrulha_oficiais': total_pameex_anepc_patrulha_oficiais,
        'total_pameex_anepc_patrulha_sargentos': total_pameex_anepc_patrulha_sargentos,
        'total_pameex_anepc_patrulha_pracas': total_pameex_anepc_patrulha_pracas,

        'nominal_pameex_anepc_patrulha': nominal_pameex_anepc_patrulha,

        'nominal_pameex_anepc_patrulha_oficiais': nominal_pameex_anepc_patrulha_oficiais,
        'nominal_pameex_anepc_patrulha_sargentos': nominal_pameex_anepc_patrulha_sargentos,
        'nominal_pameex_anepc_patrulha_pracas': nominal_pameex_anepc_patrulha_pracas,

        # ICNF #

        'total_pameex_icnf': total_pameex_icnf,
        'nominal_pameex_icnf': nominal_pameex_icnf,

        'total_pameex_icnf_oficiais': total_pameex_icnf_oficiais,
        'total_pameex_icnf_sargentos': total_pameex_icnf_sargentos,
        'total_pameex_icnf_pracas': total_pameex_icnf_pracas,

        'nominal_pameex_icnf_oficiais': nominal_pameex_icnf_oficiais,
        'nominal_pameex_icnf_sargentos': nominal_pameex_icnf_sargentos,
        'nominal_pameex_icnf_pracas': nominal_pameex_icnf_pracas,

        # ICNF - Vila Real #

        'total_pameex_icnf_vila_real': total_pameex_icnf_vila_real,
        'nominal_pameex_icnf_vila_real': nominal_pameex_icnf_vila_real,

        'total_pameex_icnf_vila_real_oficiais': total_pameex_icnf_vila_real_oficiais,
        'total_pameex_icnf_vila_real_sargentos': total_pameex_icnf_vila_real_sargentos,
        'total_pameex_icnf_vila_real_pracas': total_pameex_icnf_vila_real_pracas,

        'nominal_pameex_icnf_vila_real_oficiais': nominal_pameex_icnf_vila_real_oficiais,
        'nominal_pameex_icnf_vila_real_sargentos': nominal_pameex_icnf_vila_real_sargentos,
        'nominal_pameex_icnf_vila_real_pracas': nominal_pameex_icnf_vila_real_pracas,

        # ICNF - Viana do Castelo #

        'total_pameex_icnf_viana_castelo': total_pameex_icnf_viana_castelo,
        'nominal_pameex_icnf_viana_castelo': nominal_pameex_icnf_viana_castelo,

        'total_pameex_icnf_viana_castelo_oficiais': total_pameex_icnf_viana_castelo_oficiais,
        'total_pameex_icnf_viana_castelo_sargentos': total_pameex_icnf_viana_castelo_sargentos,
        'total_pameex_icnf_viana_castelo_pracas': total_pameex_icnf_viana_castelo_pracas,

        'nominal_pameex_icnf_viana_castelo_oficiais': nominal_pameex_icnf_viana_castelo_oficiais,
        'nominal_pameex_icnf_viana_castelo_sargentos': nominal_pameex_icnf_viana_castelo_sargentos,
        'nominal_pameex_icnf_viana_castelo_pracas': nominal_pameex_icnf_viana_castelo_pracas,
    }

    return render(request, 'gestao/pesquisas/pameex/empenhamento_diario/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_pameex, login_url='/acesso_negado/')
def pesquisas_pameex_cursos_global(request):
    global_curso = 1
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Militar"))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        "global_curso": global_curso,
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/pesquisas/pameex/cursos/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_pameex, login_url='/acesso_negado/')
def pesquisas_pameex_cursos_com_curso(request):
    com_curso = 1
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Militar") &
        Q(user__pessoa_vinculada_cursos__curso__codigo="VAPRES"))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        "com_curso": com_curso,
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/pesquisas/pameex/cursos/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_pameex, login_url='/acesso_negado/')
def pesquisas_pameex_cursos_sem_curso(request):
    sem_curso = 1
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Militar")).exclude(
        Q(user__pessoa_vinculada_cursos__curso__codigo="VAPRES"))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        "sem_curso": sem_curso,
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/pesquisas/pameex/cursos/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_pameex, login_url='/acesso_negado/')
def pesquisas_pameex_empenhamento_diario_imprimir_global(request):
    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()

    nominal_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex = total_pameex_oficiais + total_pameex_sargentos + total_pameex_pracas

    # CCS #

    nominal_ccs_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ccs_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ccs_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ccs_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ccs_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ccs_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ccs_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ccs_pameex = total_ccs_pameex_oficiais + total_ccs_pameex_sargentos + total_ccs_pameex_pracas

    # CompGE #

    nominal_compge_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_compge_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_compge_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_compge_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_compge_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_compge_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_compge_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_compge_pameex = total_compge_pameex_oficiais + total_compge_pameex_sargentos + total_compge_pameex_pracas

    # BTm #

    nominal_btm_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_btm_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_btm_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_btm_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_pameex = total_btm_pameex_oficiais + total_btm_pameex_sargentos + total_btm_pameex_pracas

    # CCS/BTm #

    nominal_btm_ccs_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_ccs_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_btm_ccs_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_ccs_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_btm_ccs_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_ccs_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_btm_ccs_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_ccs_pameex = total_btm_ccs_pameex_oficiais + total_btm_ccs_pameex_sargentos + total_btm_ccs_pameex_pracas

    # CTm #

    nominal_ctm_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctm_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ctm_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctm_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ctm_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctm_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ctm_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctm_pameex = total_ctm_pameex_oficiais + total_ctm_pameex_sargentos + total_ctm_pameex_pracas

    # CTmAp #

    nominal_ctmap_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctmap_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ctmap_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctmap_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ctmap_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctmap_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ctmap_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctmap_pameex = total_ctmap_pameex_oficiais + total_ctmap_pameex_sargentos + total_ctmap_pameex_pracas

    # ANEPC #

    nominal_pameex_anepc = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        (Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") |
         Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão"))).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") |
         Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        (Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") |
         Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão"))).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") |
         Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        (Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") |
         Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão"))).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") |
         Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        (Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") |
         Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão"))).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc = total_pameex_anepc_oficiais + total_pameex_anepc_sargentos + total_pameex_anepc_pracas

    # ANEPC - Pelotão #

    nominal_pameex_anepc_pelotao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_pelotao_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_pelotao_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_pelotao_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_pelotao_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_pelotao_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_pelotao_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_pelotao = total_pameex_anepc_pelotao_oficiais + total_pameex_anepc_pelotao_sargentos + total_pameex_anepc_pelotao_pracas

    # ANEPC - Patrulha #

    nominal_pameex_anepc_patrulha = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_patrulha_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_patrulha_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_patrulha_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_patrulha_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_patrulha_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_patrulha_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_patrulha = total_pameex_anepc_patrulha_oficiais + total_pameex_anepc_patrulha_sargentos + total_pameex_anepc_patrulha_pracas

    # ICNF #

    nominal_pameex_icnf = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf = total_pameex_icnf_oficiais + total_pameex_icnf_sargentos + total_pameex_icnf_pracas

    # ICNF - Vila Real #

    nominal_pameex_icnf_vila_real = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Vila Real")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_vila_real_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_local__nome_concelho="Vila Real") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_vila_real_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Vila Real")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_vila_real_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_local__nome_concelho="Vila Real") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_vila_real_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Vila Real")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_vila_real_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_local__nome_concelho="Vila Real") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_vila_real_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Vila Real")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_vila_real = total_pameex_icnf_vila_real_oficiais + total_pameex_icnf_vila_real_sargentos + total_pameex_icnf_vila_real_pracas

    # ICNF - Viana do Castelo #

    nominal_pameex_icnf_viana_castelo = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Viana do Castelo")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_viana_castelo_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_local__nome_concelho="Viana do Castelo") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_viana_castelo_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Viana do Castelo")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_viana_castelo_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_local__nome_concelho="Viana do Castelo") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_viana_castelo_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Viana do Castelo")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_viana_castelo_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_local__nome_concelho="Viana do Castelo") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_viana_castelo_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Viana do Castelo")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_viana_castelo = total_pameex_icnf_viana_castelo_oficiais + total_pameex_icnf_viana_castelo_sargentos + total_pameex_icnf_viana_castelo_pracas



    context = {
        'data': data,
        'data_convertida': data_convertida,
        'hoje': hoje,

        'total_pameex': total_pameex,

        'nominal_pameex': nominal_pameex,

        'total_pameex_oficiais': total_pameex_oficiais,
        'total_pameex_sargentos': total_pameex_sargentos,
        'total_pameex_pracas': total_pameex_pracas,

        'nominal_pameex_oficiais': nominal_pameex_oficiais,
        'nominal_pameex_sargentos': nominal_pameex_sargentos,
        'nominal_pameex_pracas': nominal_pameex_pracas,

        # CCS #

        'total_ccs_pameex': total_ccs_pameex,
        'nominal_ccs_pameex': nominal_ccs_pameex,

        'total_ccs_pameex_oficiais': total_ccs_pameex_oficiais,
        'total_ccs_pameex_sargentos': total_ccs_pameex_sargentos,
        'total_ccs_pameex_pracas': total_ccs_pameex_pracas,

        'nominal_ccs_pameex_oficiais': nominal_ccs_pameex_oficiais,
        'nominal_ccs_pameex_sargentos': nominal_ccs_pameex_sargentos,
        'nominal_ccs_pameex_pracas': nominal_ccs_pameex_pracas,

        # CompGE #

        'total_compge_pameex': total_compge_pameex,
        'nominal_compge_pameex': nominal_compge_pameex,

        'total_compge_pameex_oficiais': total_compge_pameex_oficiais,
        'total_compge_pameex_sargentos': total_compge_pameex_sargentos,
        'total_compge_pameex_pracas': total_compge_pameex_pracas,

        'nominal_compge_pameex_oficiais': nominal_compge_pameex_oficiais,
        'nominal_compge_pameex_sargentos': nominal_compge_pameex_sargentos,
        'nominal_compge_pameex_pracas': nominal_compge_pameex_pracas,

        # BTm #

        'total_btm_pameex': total_btm_pameex,
        'nominal_btm_pameex': nominal_btm_pameex,

        'total_btm_pameex_oficiais': total_btm_pameex_oficiais,
        'total_btm_pameex_sargentos': total_btm_pameex_sargentos,
        'total_btm_pameex_pracas': total_btm_pameex_pracas,

        'nominal_btm_pameex_oficiais': nominal_btm_pameex_oficiais,
        'nominal_btm_pameex_sargentos': nominal_btm_pameex_sargentos,
        'nominal_btm_pameex_pracas': nominal_btm_pameex_pracas,

        # CCS/BTm #

        'total_btm_ccs_pameex': total_btm_ccs_pameex,
        'nominal_btm_ccs_pameex': nominal_btm_ccs_pameex,

        'total_btm_ccs_pameex_oficiais': total_btm_ccs_pameex_oficiais,
        'total_btm_ccs_pameex_sargentos': total_btm_ccs_pameex_sargentos,
        'total_btm_ccs_pameex_pracas': total_btm_ccs_pameex_pracas,

        'nominal_btm_ccs_pameex_oficiais': nominal_btm_ccs_pameex_oficiais,
        'nominal_btm_ccs_pameex_sargentos': nominal_btm_ccs_pameex_sargentos,
        'nominal_btm_ccs_pameex_pracas': nominal_btm_ccs_pameex_pracas,

        # CTm #

        'total_ctm_pameex': total_ctm_pameex,
        'nominal_ctm_pameex': nominal_ctm_pameex,

        'total_ctm_pameex_oficiais': total_ctm_pameex_oficiais,
        'total_ctm_pameex_sargentos': total_ctm_pameex_sargentos,
        'total_ctm_pameex_pracas': total_ctm_pameex_pracas,

        'nominal_ctm_pameex_oficiais': nominal_ctm_pameex_oficiais,
        'nominal_ctm_pameex_sargentos': nominal_ctm_pameex_sargentos,
        'nominal_ctm_pameex_pracas': nominal_ctm_pameex_pracas,

        # CTmAp #

        'total_ctmap_pameex': total_ctmap_pameex,
        'nominal_ctmap_pameex': nominal_ctmap_pameex,

        'total_ctmap_pameex_oficiais': total_ctmap_pameex_oficiais,
        'total_ctmap_pameex_sargentos': total_ctmap_pameex_sargentos,
        'total_ctmap_pameex_pracas': total_ctmap_pameex_pracas,

        'nominal_ctmap_pameex_oficiais': nominal_ctmap_pameex_oficiais,
        'nominal_ctmap_pameex_sargentos': nominal_ctmap_pameex_sargentos,
        'nominal_ctmap_pameex_pracas': nominal_ctmap_pameex_pracas,

        # ANEPC #

        'total_pameex_anepc': total_pameex_anepc,
        'nominal_pameex_anepc': nominal_pameex_anepc,

        'total_pameex_anepc_oficiais': total_pameex_anepc_oficiais,
        'total_pameex_anepc_sargentos': total_pameex_anepc_sargentos,
        'total_pameex_anepc_pracas': total_pameex_anepc_pracas,

        'nominal_pameex_anepc_oficiais': nominal_pameex_anepc_oficiais,
        'nominal_pameex_anepc_sargentos': nominal_pameex_anepc_sargentos,
        'nominal_pameex_anepc_pracas': nominal_pameex_anepc_pracas,

        # ANEPC - Pelotão #

        'total_pameex_anepc_pelotao': total_pameex_anepc_pelotao,
        'nominal_pameex_anepc_pelotao': nominal_pameex_anepc_pelotao,

        'total_pameex_anepc_pelotao_oficiais': total_pameex_anepc_pelotao_oficiais,
        'total_pameex_anepc_pelotao_sargentos': total_pameex_anepc_pelotao_sargentos,
        'total_pameex_anepc_pelotao_pracas': total_pameex_anepc_pelotao_pracas,

        'nominal_pameex_anepc_pelotao_oficiais': nominal_pameex_anepc_pelotao_oficiais,
        'nominal_pameex_anepc_pelotao_sargentos': nominal_pameex_anepc_pelotao_sargentos,
        'nominal_pameex_anepc_pelotao_pracas': nominal_pameex_anepc_pelotao_pracas,

        # ANEPC - Patrulha #

        'total_pameex_anepc_patrulha': total_pameex_anepc_patrulha,

        'total_pameex_anepc_patrulha_oficiais': total_pameex_anepc_patrulha_oficiais,
        'total_pameex_anepc_patrulha_sargentos': total_pameex_anepc_patrulha_sargentos,
        'total_pameex_anepc_patrulha_pracas': total_pameex_anepc_patrulha_pracas,

        'nominal_pameex_anepc_patrulha': nominal_pameex_anepc_patrulha,

        'nominal_pameex_anepc_patrulha_oficiais': nominal_pameex_anepc_patrulha_oficiais,
        'nominal_pameex_anepc_patrulha_sargentos': nominal_pameex_anepc_patrulha_sargentos,
        'nominal_pameex_anepc_patrulha_pracas': nominal_pameex_anepc_patrulha_pracas,

        # ICNF #

        'total_pameex_icnf': total_pameex_icnf,
        'nominal_pameex_icnf': nominal_pameex_icnf,

        'total_pameex_icnf_oficiais': total_pameex_icnf_oficiais,
        'total_pameex_icnf_sargentos': total_pameex_icnf_sargentos,
        'total_pameex_icnf_pracas': total_pameex_icnf_pracas,

        'nominal_pameex_icnf_oficiais': nominal_pameex_icnf_oficiais,
        'nominal_pameex_icnf_sargentos': nominal_pameex_icnf_sargentos,
        'nominal_pameex_icnf_pracas': nominal_pameex_icnf_pracas,

        # ICNF - Vila Real #

        'total_pameex_icnf_vila_real': total_pameex_icnf_vila_real,
        'nominal_pameex_icnf_vila_real': nominal_pameex_icnf_vila_real,

        'total_pameex_icnf_vila_real_oficiais': total_pameex_icnf_vila_real_oficiais,
        'total_pameex_icnf_vila_real_sargentos': total_pameex_icnf_vila_real_sargentos,
        'total_pameex_icnf_vila_real_pracas': total_pameex_icnf_vila_real_pracas,

        'nominal_pameex_icnf_vila_real_oficiais': nominal_pameex_icnf_vila_real_oficiais,
        'nominal_pameex_icnf_vila_real_sargentos': nominal_pameex_icnf_vila_real_sargentos,
        'nominal_pameex_icnf_vila_real_pracas': nominal_pameex_icnf_vila_real_pracas,

        # ICNF - Viana do Castelo #

        'total_pameex_icnf_viana_castelo': total_pameex_icnf_viana_castelo,
        'nominal_pameex_icnf_viana_castelo': nominal_pameex_icnf_viana_castelo,

        'total_pameex_icnf_viana_castelo_oficiais': total_pameex_icnf_viana_castelo_oficiais,
        'total_pameex_icnf_viana_castelo_sargentos': total_pameex_icnf_viana_castelo_sargentos,
        'total_pameex_icnf_viana_castelo_pracas': total_pameex_icnf_viana_castelo_pracas,

        'nominal_pameex_icnf_viana_castelo_oficiais': nominal_pameex_icnf_viana_castelo_oficiais,
        'nominal_pameex_icnf_viana_castelo_sargentos': nominal_pameex_icnf_viana_castelo_sargentos,
        'nominal_pameex_icnf_viana_castelo_pracas': nominal_pameex_icnf_viana_castelo_pracas,
    }

    return render(request, 'gestao/pesquisas/pameex/empenhamento_diario/listagens/global.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_pameex, login_url='/acesso_negado/')
def pesquisas_pameex_empenhamento_diario_imprimir_pameex(request):
    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()

    nominal_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex = total_pameex_oficiais + total_pameex_sargentos + total_pameex_pracas

    # CCS #

    nominal_ccs_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ccs_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ccs_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ccs_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ccs_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ccs_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ccs_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ccs_pameex = total_ccs_pameex_oficiais + total_ccs_pameex_sargentos + total_ccs_pameex_pracas

    # CompGE #

    nominal_compge_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_compge_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_compge_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_compge_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_compge_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_compge_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_compge_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_compge_pameex = total_compge_pameex_oficiais + total_compge_pameex_sargentos + total_compge_pameex_pracas

    # BTm #

    nominal_btm_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_btm_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_btm_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_btm_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_pameex = total_btm_pameex_oficiais + total_btm_pameex_sargentos + total_btm_pameex_pracas

    # CCS/BTm #

    nominal_btm_ccs_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_ccs_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_btm_ccs_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_ccs_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_btm_ccs_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_ccs_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_btm_ccs_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_ccs_pameex = total_btm_ccs_pameex_oficiais + total_btm_ccs_pameex_sargentos + total_btm_ccs_pameex_pracas

    # CTm #

    nominal_ctm_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctm_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ctm_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctm_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ctm_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctm_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ctm_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctm_pameex = total_ctm_pameex_oficiais + total_ctm_pameex_sargentos + total_ctm_pameex_pracas

    # CTmAp #

    nominal_ctmap_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctmap_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ctmap_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctmap_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ctmap_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctmap_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ctmap_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctmap_pameex = total_ctmap_pameex_oficiais + total_ctmap_pameex_sargentos + total_ctmap_pameex_pracas

    # ANEPC #

    nominal_pameex_anepc = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        (Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") |
         Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão"))).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") |
         Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        (Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") |
         Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão"))).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") |
         Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        (Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") |
         Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão"))).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") |
         Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        (Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") |
         Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão"))).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc = total_pameex_anepc_oficiais + total_pameex_anepc_sargentos + total_pameex_anepc_pracas

    # ANEPC - Pelotão #

    nominal_pameex_anepc_pelotao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_pelotao_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_pelotao_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_pelotao_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_pelotao_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_pelotao_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_pelotao_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_pelotao = total_pameex_anepc_pelotao_oficiais + total_pameex_anepc_pelotao_sargentos + total_pameex_anepc_pelotao_pracas

    # ANEPC - Patrulha #

    nominal_pameex_anepc_patrulha = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_patrulha_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_patrulha_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_patrulha_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_patrulha_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_patrulha_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_patrulha_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_patrulha = total_pameex_anepc_patrulha_oficiais + total_pameex_anepc_patrulha_sargentos + total_pameex_anepc_patrulha_pracas

    # ICNF #

    nominal_pameex_icnf = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf = total_pameex_icnf_oficiais + total_pameex_icnf_sargentos + total_pameex_icnf_pracas

    # ICNF - Vila Real #

    nominal_pameex_icnf_vila_real = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Vila Real")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_vila_real_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_local__nome_concelho="Vila Real") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_vila_real_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Vila Real")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_vila_real_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_local__nome_concelho="Vila Real") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_vila_real_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Vila Real")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_vila_real_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_local__nome_concelho="Vila Real") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_vila_real_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Vila Real")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_vila_real = total_pameex_icnf_vila_real_oficiais + total_pameex_icnf_vila_real_sargentos + total_pameex_icnf_vila_real_pracas

    # ICNF - Viana do Castelo #

    nominal_pameex_icnf_viana_castelo = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Viana do Castelo")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_viana_castelo_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_local__nome_concelho="Viana do Castelo") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_viana_castelo_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Viana do Castelo")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_viana_castelo_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_local__nome_concelho="Viana do Castelo") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_viana_castelo_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Viana do Castelo")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_viana_castelo_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_local__nome_concelho="Viana do Castelo") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_viana_castelo_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Viana do Castelo")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_viana_castelo = total_pameex_icnf_viana_castelo_oficiais + total_pameex_icnf_viana_castelo_sargentos + total_pameex_icnf_viana_castelo_pracas



    context = {
        'data': data,
        'data_convertida': data_convertida,
        'hoje': hoje,

        'total_pameex': total_pameex,

        'nominal_pameex': nominal_pameex,

        'total_pameex_oficiais': total_pameex_oficiais,
        'total_pameex_sargentos': total_pameex_sargentos,
        'total_pameex_pracas': total_pameex_pracas,

        'nominal_pameex_oficiais': nominal_pameex_oficiais,
        'nominal_pameex_sargentos': nominal_pameex_sargentos,
        'nominal_pameex_pracas': nominal_pameex_pracas,

        # CCS #

        'total_ccs_pameex': total_ccs_pameex,
        'nominal_ccs_pameex': nominal_ccs_pameex,

        'total_ccs_pameex_oficiais': total_ccs_pameex_oficiais,
        'total_ccs_pameex_sargentos': total_ccs_pameex_sargentos,
        'total_ccs_pameex_pracas': total_ccs_pameex_pracas,

        'nominal_ccs_pameex_oficiais': nominal_ccs_pameex_oficiais,
        'nominal_ccs_pameex_sargentos': nominal_ccs_pameex_sargentos,
        'nominal_ccs_pameex_pracas': nominal_ccs_pameex_pracas,

        # CompGE #

        'total_compge_pameex': total_compge_pameex,
        'nominal_compge_pameex': nominal_compge_pameex,

        'total_compge_pameex_oficiais': total_compge_pameex_oficiais,
        'total_compge_pameex_sargentos': total_compge_pameex_sargentos,
        'total_compge_pameex_pracas': total_compge_pameex_pracas,

        'nominal_compge_pameex_oficiais': nominal_compge_pameex_oficiais,
        'nominal_compge_pameex_sargentos': nominal_compge_pameex_sargentos,
        'nominal_compge_pameex_pracas': nominal_compge_pameex_pracas,

        # BTm #

        'total_btm_pameex': total_btm_pameex,
        'nominal_btm_pameex': nominal_btm_pameex,

        'total_btm_pameex_oficiais': total_btm_pameex_oficiais,
        'total_btm_pameex_sargentos': total_btm_pameex_sargentos,
        'total_btm_pameex_pracas': total_btm_pameex_pracas,

        'nominal_btm_pameex_oficiais': nominal_btm_pameex_oficiais,
        'nominal_btm_pameex_sargentos': nominal_btm_pameex_sargentos,
        'nominal_btm_pameex_pracas': nominal_btm_pameex_pracas,

        # CCS/BTm #

        'total_btm_ccs_pameex': total_btm_ccs_pameex,
        'nominal_btm_ccs_pameex': nominal_btm_ccs_pameex,

        'total_btm_ccs_pameex_oficiais': total_btm_ccs_pameex_oficiais,
        'total_btm_ccs_pameex_sargentos': total_btm_ccs_pameex_sargentos,
        'total_btm_ccs_pameex_pracas': total_btm_ccs_pameex_pracas,

        'nominal_btm_ccs_pameex_oficiais': nominal_btm_ccs_pameex_oficiais,
        'nominal_btm_ccs_pameex_sargentos': nominal_btm_ccs_pameex_sargentos,
        'nominal_btm_ccs_pameex_pracas': nominal_btm_ccs_pameex_pracas,

        # CTm #

        'total_ctm_pameex': total_ctm_pameex,
        'nominal_ctm_pameex': nominal_ctm_pameex,

        'total_ctm_pameex_oficiais': total_ctm_pameex_oficiais,
        'total_ctm_pameex_sargentos': total_ctm_pameex_sargentos,
        'total_ctm_pameex_pracas': total_ctm_pameex_pracas,

        'nominal_ctm_pameex_oficiais': nominal_ctm_pameex_oficiais,
        'nominal_ctm_pameex_sargentos': nominal_ctm_pameex_sargentos,
        'nominal_ctm_pameex_pracas': nominal_ctm_pameex_pracas,

        # CTmAp #

        'total_ctmap_pameex': total_ctmap_pameex,
        'nominal_ctmap_pameex': nominal_ctmap_pameex,

        'total_ctmap_pameex_oficiais': total_ctmap_pameex_oficiais,
        'total_ctmap_pameex_sargentos': total_ctmap_pameex_sargentos,
        'total_ctmap_pameex_pracas': total_ctmap_pameex_pracas,

        'nominal_ctmap_pameex_oficiais': nominal_ctmap_pameex_oficiais,
        'nominal_ctmap_pameex_sargentos': nominal_ctmap_pameex_sargentos,
        'nominal_ctmap_pameex_pracas': nominal_ctmap_pameex_pracas,

        # ANEPC #

        'total_pameex_anepc': total_pameex_anepc,
        'nominal_pameex_anepc': nominal_pameex_anepc,

        'total_pameex_anepc_oficiais': total_pameex_anepc_oficiais,
        'total_pameex_anepc_sargentos': total_pameex_anepc_sargentos,
        'total_pameex_anepc_pracas': total_pameex_anepc_pracas,

        'nominal_pameex_anepc_oficiais': nominal_pameex_anepc_oficiais,
        'nominal_pameex_anepc_sargentos': nominal_pameex_anepc_sargentos,
        'nominal_pameex_anepc_pracas': nominal_pameex_anepc_pracas,

        # ANEPC - Pelotão #

        'total_pameex_anepc_pelotao': total_pameex_anepc_pelotao,
        'nominal_pameex_anepc_pelotao': nominal_pameex_anepc_pelotao,

        'total_pameex_anepc_pelotao_oficiais': total_pameex_anepc_pelotao_oficiais,
        'total_pameex_anepc_pelotao_sargentos': total_pameex_anepc_pelotao_sargentos,
        'total_pameex_anepc_pelotao_pracas': total_pameex_anepc_pelotao_pracas,

        'nominal_pameex_anepc_pelotao_oficiais': nominal_pameex_anepc_pelotao_oficiais,
        'nominal_pameex_anepc_pelotao_sargentos': nominal_pameex_anepc_pelotao_sargentos,
        'nominal_pameex_anepc_pelotao_pracas': nominal_pameex_anepc_pelotao_pracas,

        # ANEPC - Patrulha #

        'total_pameex_anepc_patrulha': total_pameex_anepc_patrulha,

        'total_pameex_anepc_patrulha_oficiais': total_pameex_anepc_patrulha_oficiais,
        'total_pameex_anepc_patrulha_sargentos': total_pameex_anepc_patrulha_sargentos,
        'total_pameex_anepc_patrulha_pracas': total_pameex_anepc_patrulha_pracas,

        'nominal_pameex_anepc_patrulha': nominal_pameex_anepc_patrulha,

        'nominal_pameex_anepc_patrulha_oficiais': nominal_pameex_anepc_patrulha_oficiais,
        'nominal_pameex_anepc_patrulha_sargentos': nominal_pameex_anepc_patrulha_sargentos,
        'nominal_pameex_anepc_patrulha_pracas': nominal_pameex_anepc_patrulha_pracas,

        # ICNF #

        'total_pameex_icnf': total_pameex_icnf,
        'nominal_pameex_icnf': nominal_pameex_icnf,

        'total_pameex_icnf_oficiais': total_pameex_icnf_oficiais,
        'total_pameex_icnf_sargentos': total_pameex_icnf_sargentos,
        'total_pameex_icnf_pracas': total_pameex_icnf_pracas,

        'nominal_pameex_icnf_oficiais': nominal_pameex_icnf_oficiais,
        'nominal_pameex_icnf_sargentos': nominal_pameex_icnf_sargentos,
        'nominal_pameex_icnf_pracas': nominal_pameex_icnf_pracas,

        # ICNF - Vila Real #

        'total_pameex_icnf_vila_real': total_pameex_icnf_vila_real,
        'nominal_pameex_icnf_vila_real': nominal_pameex_icnf_vila_real,

        'total_pameex_icnf_vila_real_oficiais': total_pameex_icnf_vila_real_oficiais,
        'total_pameex_icnf_vila_real_sargentos': total_pameex_icnf_vila_real_sargentos,
        'total_pameex_icnf_vila_real_pracas': total_pameex_icnf_vila_real_pracas,

        'nominal_pameex_icnf_vila_real_oficiais': nominal_pameex_icnf_vila_real_oficiais,
        'nominal_pameex_icnf_vila_real_sargentos': nominal_pameex_icnf_vila_real_sargentos,
        'nominal_pameex_icnf_vila_real_pracas': nominal_pameex_icnf_vila_real_pracas,

        # ICNF - Viana do Castelo #

        'total_pameex_icnf_viana_castelo': total_pameex_icnf_viana_castelo,
        'nominal_pameex_icnf_viana_castelo': nominal_pameex_icnf_viana_castelo,

        'total_pameex_icnf_viana_castelo_oficiais': total_pameex_icnf_viana_castelo_oficiais,
        'total_pameex_icnf_viana_castelo_sargentos': total_pameex_icnf_viana_castelo_sargentos,
        'total_pameex_icnf_viana_castelo_pracas': total_pameex_icnf_viana_castelo_pracas,

        'nominal_pameex_icnf_viana_castelo_oficiais': nominal_pameex_icnf_viana_castelo_oficiais,
        'nominal_pameex_icnf_viana_castelo_sargentos': nominal_pameex_icnf_viana_castelo_sargentos,
        'nominal_pameex_icnf_viana_castelo_pracas': nominal_pameex_icnf_viana_castelo_pracas,
    }

    return render(request, 'gestao/pesquisas/pameex/empenhamento_diario/listagens/pameex.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_pameex, login_url='/acesso_negado/')
def pesquisas_pameex_empenhamento_diario_imprimir_faunos(request):
    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    hoje = timezone.now()

    nominal_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex = total_pameex_oficiais + total_pameex_sargentos + total_pameex_pracas

    # CCS #

    nominal_ccs_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ccs_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ccs_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ccs_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ccs_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ccs_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ccs_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ccs_pameex = total_ccs_pameex_oficiais + total_ccs_pameex_sargentos + total_ccs_pameex_pracas

    # CompGE #

    nominal_compge_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_compge_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_compge_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_compge_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_compge_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_compge_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_compge_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_compge_pameex = total_compge_pameex_oficiais + total_compge_pameex_sargentos + total_compge_pameex_pracas

    # BTm #

    nominal_btm_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_btm_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_btm_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_btm_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_pameex = total_btm_pameex_oficiais + total_btm_pameex_sargentos + total_btm_pameex_pracas

    # CCS/BTm #

    nominal_btm_ccs_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_ccs_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_btm_ccs_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_ccs_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_btm_ccs_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_ccs_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_btm_ccs_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_btm_ccs_pameex = total_btm_ccs_pameex_oficiais + total_btm_ccs_pameex_sargentos + total_btm_ccs_pameex_pracas

    # CTm #

    nominal_ctm_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctm_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ctm_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctm_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ctm_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctm_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ctm_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctm_pameex = total_ctm_pameex_oficiais + total_ctm_pameex_sargentos + total_ctm_pameex_pracas

    # CTmAp #

    nominal_ctmap_pameex = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctmap_pameex_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ctmap_pameex_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctmap_pameex_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ctmap_pameex_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctmap_pameex_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo__isnull=False) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_ctmap_pameex_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo__isnull=False)).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_ctmap_pameex = total_ctmap_pameex_oficiais + total_ctmap_pameex_sargentos + total_ctmap_pameex_pracas

    # ANEPC #

    nominal_pameex_anepc = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        (Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") |
         Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão"))).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") |
         Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        (Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") |
         Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão"))).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") |
         Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        (Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") |
         Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão"))).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") |
         Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        (Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") |
         Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão"))).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc = total_pameex_anepc_oficiais + total_pameex_anepc_sargentos + total_pameex_anepc_pracas

    # ANEPC - Pelotão #

    nominal_pameex_anepc_pelotao = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_pelotao_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_pelotao_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_pelotao_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_pelotao_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_pelotao_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_pelotao_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Pelotão rescaldo e vigilâcia pós-incêndio")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_pelotao = total_pameex_anepc_pelotao_oficiais + total_pameex_anepc_pelotao_sargentos + total_pameex_anepc_pelotao_pracas

    # ANEPC - Patrulha #

    nominal_pameex_anepc_patrulha = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_patrulha_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_patrulha_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_patrulha_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_patrulha_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_patrulha_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_anepc_patrulha_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="PAMEEx - Patrulha de vigilância e dissuasão")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_anepc_patrulha = total_pameex_anepc_patrulha_oficiais + total_pameex_anepc_patrulha_sargentos + total_pameex_anepc_patrulha_pracas

    # ICNF #

    nominal_pameex_icnf = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf = total_pameex_icnf_oficiais + total_pameex_icnf_sargentos + total_pameex_icnf_pracas

    # ICNF - Vila Real #

    nominal_pameex_icnf_vila_real = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Vila Real")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_vila_real_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_local__nome_concelho="Vila Real") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_vila_real_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Vila Real")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_vila_real_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_local__nome_concelho="Vila Real") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_vila_real_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Vila Real")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_vila_real_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_local__nome_concelho="Vila Real") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_vila_real_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Vila Real")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_vila_real = total_pameex_icnf_vila_real_oficiais + total_pameex_icnf_vila_real_sargentos + total_pameex_icnf_vila_real_pracas

    # ICNF - Viana do Castelo #

    nominal_pameex_icnf_viana_castelo = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Viana do Castelo")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_viana_castelo_oficiais = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_local__nome_concelho="Viana do Castelo") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_viana_castelo_oficiais = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Viana do Castelo")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_viana_castelo_sargentos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_local__nome_concelho="Viana do Castelo") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_viana_castelo_sargentos = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Viana do Castelo")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_viana_castelo_pracas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Guia de Marcha") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_tipo="Faunos") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__pameex_local__nome_concelho="Viana do Castelo") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    ).count()

    nominal_pameex_icnf_viana_castelo_pracas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) &
        Q(data_hora_inicio__lte=data_convertida) &
        Q(data_hora_fim__gt=data_convertida) &
        Q(situacao_diaria__situacao="Guia de Marcha") &
        Q(pameex_tipo="Faunos") &
        Q(pameex_local__nome_concelho="Viana do Castelo")).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")

    total_pameex_icnf_viana_castelo = total_pameex_icnf_viana_castelo_oficiais + total_pameex_icnf_viana_castelo_sargentos + total_pameex_icnf_viana_castelo_pracas



    context = {
        'data': data,
        'data_convertida': data_convertida,
        'hoje': hoje,

        'total_pameex': total_pameex,

        'nominal_pameex': nominal_pameex,

        'total_pameex_oficiais': total_pameex_oficiais,
        'total_pameex_sargentos': total_pameex_sargentos,
        'total_pameex_pracas': total_pameex_pracas,

        'nominal_pameex_oficiais': nominal_pameex_oficiais,
        'nominal_pameex_sargentos': nominal_pameex_sargentos,
        'nominal_pameex_pracas': nominal_pameex_pracas,

        # CCS #

        'total_ccs_pameex': total_ccs_pameex,
        'nominal_ccs_pameex': nominal_ccs_pameex,

        'total_ccs_pameex_oficiais': total_ccs_pameex_oficiais,
        'total_ccs_pameex_sargentos': total_ccs_pameex_sargentos,
        'total_ccs_pameex_pracas': total_ccs_pameex_pracas,

        'nominal_ccs_pameex_oficiais': nominal_ccs_pameex_oficiais,
        'nominal_ccs_pameex_sargentos': nominal_ccs_pameex_sargentos,
        'nominal_ccs_pameex_pracas': nominal_ccs_pameex_pracas,

        # CompGE #

        'total_compge_pameex': total_compge_pameex,
        'nominal_compge_pameex': nominal_compge_pameex,

        'total_compge_pameex_oficiais': total_compge_pameex_oficiais,
        'total_compge_pameex_sargentos': total_compge_pameex_sargentos,
        'total_compge_pameex_pracas': total_compge_pameex_pracas,

        'nominal_compge_pameex_oficiais': nominal_compge_pameex_oficiais,
        'nominal_compge_pameex_sargentos': nominal_compge_pameex_sargentos,
        'nominal_compge_pameex_pracas': nominal_compge_pameex_pracas,

        # BTm #

        'total_btm_pameex': total_btm_pameex,
        'nominal_btm_pameex': nominal_btm_pameex,

        'total_btm_pameex_oficiais': total_btm_pameex_oficiais,
        'total_btm_pameex_sargentos': total_btm_pameex_sargentos,
        'total_btm_pameex_pracas': total_btm_pameex_pracas,

        'nominal_btm_pameex_oficiais': nominal_btm_pameex_oficiais,
        'nominal_btm_pameex_sargentos': nominal_btm_pameex_sargentos,
        'nominal_btm_pameex_pracas': nominal_btm_pameex_pracas,

        # CCS/BTm #

        'total_btm_ccs_pameex': total_btm_ccs_pameex,
        'nominal_btm_ccs_pameex': nominal_btm_ccs_pameex,

        'total_btm_ccs_pameex_oficiais': total_btm_ccs_pameex_oficiais,
        'total_btm_ccs_pameex_sargentos': total_btm_ccs_pameex_sargentos,
        'total_btm_ccs_pameex_pracas': total_btm_ccs_pameex_pracas,

        'nominal_btm_ccs_pameex_oficiais': nominal_btm_ccs_pameex_oficiais,
        'nominal_btm_ccs_pameex_sargentos': nominal_btm_ccs_pameex_sargentos,
        'nominal_btm_ccs_pameex_pracas': nominal_btm_ccs_pameex_pracas,

        # CTm #

        'total_ctm_pameex': total_ctm_pameex,
        'nominal_ctm_pameex': nominal_ctm_pameex,

        'total_ctm_pameex_oficiais': total_ctm_pameex_oficiais,
        'total_ctm_pameex_sargentos': total_ctm_pameex_sargentos,
        'total_ctm_pameex_pracas': total_ctm_pameex_pracas,

        'nominal_ctm_pameex_oficiais': nominal_ctm_pameex_oficiais,
        'nominal_ctm_pameex_sargentos': nominal_ctm_pameex_sargentos,
        'nominal_ctm_pameex_pracas': nominal_ctm_pameex_pracas,

        # CTmAp #

        'total_ctmap_pameex': total_ctmap_pameex,
        'nominal_ctmap_pameex': nominal_ctmap_pameex,

        'total_ctmap_pameex_oficiais': total_ctmap_pameex_oficiais,
        'total_ctmap_pameex_sargentos': total_ctmap_pameex_sargentos,
        'total_ctmap_pameex_pracas': total_ctmap_pameex_pracas,

        'nominal_ctmap_pameex_oficiais': nominal_ctmap_pameex_oficiais,
        'nominal_ctmap_pameex_sargentos': nominal_ctmap_pameex_sargentos,
        'nominal_ctmap_pameex_pracas': nominal_ctmap_pameex_pracas,

        # ANEPC #

        'total_pameex_anepc': total_pameex_anepc,
        'nominal_pameex_anepc': nominal_pameex_anepc,

        'total_pameex_anepc_oficiais': total_pameex_anepc_oficiais,
        'total_pameex_anepc_sargentos': total_pameex_anepc_sargentos,
        'total_pameex_anepc_pracas': total_pameex_anepc_pracas,

        'nominal_pameex_anepc_oficiais': nominal_pameex_anepc_oficiais,
        'nominal_pameex_anepc_sargentos': nominal_pameex_anepc_sargentos,
        'nominal_pameex_anepc_pracas': nominal_pameex_anepc_pracas,

        # ANEPC - Pelotão #

        'total_pameex_anepc_pelotao': total_pameex_anepc_pelotao,
        'nominal_pameex_anepc_pelotao': nominal_pameex_anepc_pelotao,

        'total_pameex_anepc_pelotao_oficiais': total_pameex_anepc_pelotao_oficiais,
        'total_pameex_anepc_pelotao_sargentos': total_pameex_anepc_pelotao_sargentos,
        'total_pameex_anepc_pelotao_pracas': total_pameex_anepc_pelotao_pracas,

        'nominal_pameex_anepc_pelotao_oficiais': nominal_pameex_anepc_pelotao_oficiais,
        'nominal_pameex_anepc_pelotao_sargentos': nominal_pameex_anepc_pelotao_sargentos,
        'nominal_pameex_anepc_pelotao_pracas': nominal_pameex_anepc_pelotao_pracas,

        # ANEPC - Patrulha #

        'total_pameex_anepc_patrulha': total_pameex_anepc_patrulha,

        'total_pameex_anepc_patrulha_oficiais': total_pameex_anepc_patrulha_oficiais,
        'total_pameex_anepc_patrulha_sargentos': total_pameex_anepc_patrulha_sargentos,
        'total_pameex_anepc_patrulha_pracas': total_pameex_anepc_patrulha_pracas,

        'nominal_pameex_anepc_patrulha': nominal_pameex_anepc_patrulha,

        'nominal_pameex_anepc_patrulha_oficiais': nominal_pameex_anepc_patrulha_oficiais,
        'nominal_pameex_anepc_patrulha_sargentos': nominal_pameex_anepc_patrulha_sargentos,
        'nominal_pameex_anepc_patrulha_pracas': nominal_pameex_anepc_patrulha_pracas,

        # ICNF #

        'total_pameex_icnf': total_pameex_icnf,
        'nominal_pameex_icnf': nominal_pameex_icnf,

        'total_pameex_icnf_oficiais': total_pameex_icnf_oficiais,
        'total_pameex_icnf_sargentos': total_pameex_icnf_sargentos,
        'total_pameex_icnf_pracas': total_pameex_icnf_pracas,

        'nominal_pameex_icnf_oficiais': nominal_pameex_icnf_oficiais,
        'nominal_pameex_icnf_sargentos': nominal_pameex_icnf_sargentos,
        'nominal_pameex_icnf_pracas': nominal_pameex_icnf_pracas,

        # ICNF - Vila Real #

        'total_pameex_icnf_vila_real': total_pameex_icnf_vila_real,
        'nominal_pameex_icnf_vila_real': nominal_pameex_icnf_vila_real,

        'total_pameex_icnf_vila_real_oficiais': total_pameex_icnf_vila_real_oficiais,
        'total_pameex_icnf_vila_real_sargentos': total_pameex_icnf_vila_real_sargentos,
        'total_pameex_icnf_vila_real_pracas': total_pameex_icnf_vila_real_pracas,

        'nominal_pameex_icnf_vila_real_oficiais': nominal_pameex_icnf_vila_real_oficiais,
        'nominal_pameex_icnf_vila_real_sargentos': nominal_pameex_icnf_vila_real_sargentos,
        'nominal_pameex_icnf_vila_real_pracas': nominal_pameex_icnf_vila_real_pracas,

        # ICNF - Viana do Castelo #

        'total_pameex_icnf_viana_castelo': total_pameex_icnf_viana_castelo,
        'nominal_pameex_icnf_viana_castelo': nominal_pameex_icnf_viana_castelo,

        'total_pameex_icnf_viana_castelo_oficiais': total_pameex_icnf_viana_castelo_oficiais,
        'total_pameex_icnf_viana_castelo_sargentos': total_pameex_icnf_viana_castelo_sargentos,
        'total_pameex_icnf_viana_castelo_pracas': total_pameex_icnf_viana_castelo_pracas,

        'nominal_pameex_icnf_viana_castelo_oficiais': nominal_pameex_icnf_viana_castelo_oficiais,
        'nominal_pameex_icnf_viana_castelo_sargentos': nominal_pameex_icnf_viana_castelo_sargentos,
        'nominal_pameex_icnf_viana_castelo_pracas': nominal_pameex_icnf_viana_castelo_pracas,
    }

    return render(request, 'gestao/pesquisas/pameex/empenhamento_diario/listagens/faunos.html', context)

