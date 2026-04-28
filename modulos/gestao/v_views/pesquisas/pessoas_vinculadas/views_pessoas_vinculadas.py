from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.gestao.decorators import *
from django.contrib.auth import update_session_auth_hash
from django.db.models import Q, F, Count
from datetime import timedelta
from modulos.qop.models import *


# Pesquisas - Pessoas Vinculadas
@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_pessoas_vinculadas, login_url='/acesso_negado/')
def pesquisas_pessoas_vinculadas_ativas(request):
    funcoes_organicas = QOPCargoPostoPessoal.objects.all()
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'funcoes_organicas': funcoes_organicas,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/pesquisas/pessoas_vinculadas/lista.html', context)



@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_pessoas_vinculadas, login_url='/acesso_negado/')
def pesquisas_pessoas_geral(request):

    pessoas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_identificacao__data_inicio_situacao__isnull=False) &
        Q(user__pessoa_vinculada_colocacao__data_colocacao_unidade_estabelecimento_orgao__isnull=False) &
        ~Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).order_by('-id')

    nr_pessoas = pessoas.count()
    context = {
        'pessoas': pessoas,
        'nr_pessoas': nr_pessoas,
    }

    return render(request, 'gestao/pesquisas/pessoas_vinculadas/geral.html', context)