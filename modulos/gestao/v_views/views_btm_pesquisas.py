from django.contrib import messages
from django.http import HttpResponseRedirect
from modulos.gestao.templates_secretarias import render_secretaria
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.permissoes import admin_btm_secretaria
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

# Moradas
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_pesquisas_moradas(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render_secretaria(request, 'gestao/comum/pesquisas/moradas/lista.html', context, area="btm")


# Contactos
@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_secretaria_pesquisas_contactos(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render_secretaria(request, 'gestao/comum/pesquisas/contactos/lista.html', context, area="btm")
