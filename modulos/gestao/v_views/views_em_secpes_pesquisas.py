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


# PESQUISAS

# Index
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_pesquisas(request):
    return render(request, 'gestao/em/secpes/pessoal/pesquisas/index.html')


# Moradas
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_pesquisas_moradas(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/em/secpes/pessoal/pesquisas/moradas/lista.html', context)


# Moradas - Imprimir
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_pesquisas_moradas_imprimir(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/em/secpes/pessoal/pesquisas/listagens/moradas.html', context)


# Contactos
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_pesquisas_contactos(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/em/secpes/pessoal/pesquisas/contactos/lista.html', context)


# Contactos - Imprimir
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_pesquisas_contactos_imprimir(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/em/secpes/pessoal/pesquisas/listagens/contactos.html', context)


# LISTAGENS


# Pessoas Vinculadas
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_pesquisas_pessoas_vinculadas_imprimir(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/em/secpes/pessoal/pesquisas/listagens/pessoas_vinculadas.html', context)


# GMP - AGPS
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_pesquisas_gmp_agps_imprimir(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/em/secpes/pessoal/pesquisas/listagens/gmp_agps.html', context)


# Impedimentos/Funções/Cargos
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_pesquisas_impedimentos_imprimir(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/em/secpes/pessoal/pesquisas/listagens/impedimentos_funcoes_cargos.html', context)


# Aniversários
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_pesquisas_aniversarios_imprimir(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by('user__pessoa_vinculada_naturalidade__data_nascimento__month', 'user__pessoa_vinculada_naturalidade__data_nascimento__day')

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/em/secpes/pessoal/pesquisas/listagens/aniversarios.html', context)


# Cartas de Condução
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_pesquisas_cartas_conducao_imprimir(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/em/secpes/pessoal/pesquisas/listagens/cartas_conducao.html', context)


# Documentos/Validades
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_pesquisas_documentos_validades(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    agora = timezone.now().date()
    soma_30_dias = timezone.now() + datetime.timedelta(days=30)
    agora_mais_30_dias = soma_30_dias.date()

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'agora': agora,
        'agora_mais_30_dias': agora_mais_30_dias,
    }

    return render(request, 'gestao/em/secpes/pessoal/pesquisas/listagens/documentos_validades.html', context)


# Documentos/Validades - CC
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_pesquisas_documentos_cartao_cidadao_validade(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    agora = timezone.now().date()
    soma_30_dias = timezone.now() + datetime.timedelta(days=30)
    agora_mais_30_dias = soma_30_dias.date()

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'agora': agora,
        'agora_mais_30_dias': agora_mais_30_dias,
    }

    return render(request, 'gestao/em/secpes/pessoal/pesquisas/listagens/cartao_cidadao.html', context)


# Documentos/Validades - BIM / CIM
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_pesquisas_documentos_bim_cim_validade(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    agora = timezone.now().date()
    soma_30_dias = timezone.now() + datetime.timedelta(days=30)
    agora_mais_30_dias = soma_30_dias.date()

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'agora': agora,
        'agora_mais_30_dias': agora_mais_30_dias,
    }

    return render(request, 'gestao/em/secpes/pessoal/pesquisas/listagens/bim_cim.html', context)


# Documentos/Validades - ADM
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_pesquisas_documentos_adm_validade(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    agora = timezone.now().date()
    soma_30_dias = timezone.now() + datetime.timedelta(days=30)
    agora_mais_30_dias = soma_30_dias.date()

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'agora': agora,
        'agora_mais_30_dias': agora_mais_30_dias,
    }

    return render(request, 'gestao/em/secpes/pessoal/pesquisas/listagens/adm.html', context)


# Documentos/Validades - CCM
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_pesquisas_documentos_carta_conducao_militar_validade(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    agora = timezone.now().date()
    soma_30_dias = timezone.now() + datetime.timedelta(days=30)
    agora_mais_30_dias = soma_30_dias.date()

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'agora': agora,
        'agora_mais_30_dias': agora_mais_30_dias,
    }

    return render(request, 'gestao/em/secpes/pessoal/pesquisas/listagens/carta_conducao_militar.html', context)


# Documentos/Validades - CCC
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_pesquisas_documentos_carta_conducao_civil_validade(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    agora = timezone.now().date()
    soma_30_dias = timezone.now() + datetime.timedelta(days=30)
    agora_mais_30_dias = soma_30_dias.date()

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'agora': agora,
        'agora_mais_30_dias': agora_mais_30_dias,
    }

    return render(request, 'gestao/em/secpes/pessoal/pesquisas/listagens/carta_conducao_civil.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_pesquisas_cursos_imprimir(request):
    curso_get = request.GET.get('curso')

    if curso_get != '' and curso_get is not None:
        curso_show = Cursos.objects.filter(id=curso_get)
    else:
        curso_show = 'N/D'

    pessoas_vinculadas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'curso_show': curso_show,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/em/secpes/pessoal/pesquisas/listagens/cursos.html', context)
