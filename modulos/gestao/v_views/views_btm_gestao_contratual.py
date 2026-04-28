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


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_gestao_contratual_lista(request):
    hoje = timezone.now().date()

    inicio_rv_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS"))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(regime_inicial="RV")
        &
        Q(data_incorporacao__gt=hoje - relativedelta(years=1))
    )

    inicio_rc_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS"))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(regime_inicial="RC")
        &
        Q(data_fim_instrucao_complementar__gt=hoje - relativedelta(years=1))
    )

    pessoas_vinculadas = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS"))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        (Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV") |
         Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC"))
    )

    pessoas_vinculadas_filter = PessoasVinculadasFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'hoje': hoje,
        'inicio_rv_direito_alimentacao': inicio_rv_direito_alimentacao,
        'inicio_rc_direito_alimentacao': inicio_rc_direito_alimentacao,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/btm/secretaria/gestao_efetivos/gestao_contratual/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_gestao_contratual_imprimir(request):
    hoje = timezone.now().date()

    pessoas_vinculadas = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS"))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        (Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV") |
         Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC"))
    )

    pessoas_vinculadas_filter = PessoasVinculadasFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'hoje': hoje,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/btm/secretaria/gestao_efetivos/gestao_contratual/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_gestao_contratual_individual_editar(request, pk=None):
    hoje = timezone.now().date()
    user = get_object_or_404(User, id=pk)
    gestao_contratual = get_object_or_404(PessoaVinculadaGestaoContratual, id=pk)
    form = PessoaVinculadaGestaoContratualForm(request.POST or None, request.FILES or None, instance=gestao_contratual)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação Contratual editada com sucesso!')
        return HttpResponseRedirect(reverse("btm_gestao_contratual_individual_editar", kwargs={'pk': pk}))

    context = {
        "hoje": hoje,
        "user": user,
        "gestao_contratual": gestao_contratual,
        "form": form,
    }

    return render(request,
                  'gestao/btm/secretaria/gestao_efetivos/gestao_contratual/editar.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_gestao_contratual_individual_modelo_16(request, pk=None):

    user = get_object_or_404(User, id=pk)
    funcao_organica = QOPCargoPostoPessoal.objects.filter(pessoa_vinculada_id=pk)
    check_funcao = funcao_organica.count() > 0
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)

    context = {
        "user": user,
        "funcao_organica": funcao_organica,
        "pessoa_vinculada": pessoa_vinculada,
        "check_funcao": check_funcao,
    }

    return render(request, 'gestao/btm/secretaria/gestao_efetivos/gestao_contratual/modelo_16.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_gestao_contratual_individual_requerimento(request, pk=None):

    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)

    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
    }

    return render(request, 'gestao/btm/secretaria/gestao_efetivos/gestao_contratual/requerimento.html', context)
