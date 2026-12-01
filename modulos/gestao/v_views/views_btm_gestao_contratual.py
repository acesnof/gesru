from django.contrib import messages
from django.http import HttpResponseRedirect
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.permissoes import admin_btm_secretaria
from django.db.models import Q
from modulos.qop.models import QOPCargoPostoPessoal
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.templates_secretarias import render_secretaria
from django.shortcuts import get_object_or_404, redirect, render
import os
import subprocess
import tempfile
from datetime import date

from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_gestao_contratual_lista(request):
    hoje = timezone.now().date()

    inicio_rv_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        )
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
        (
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        )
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
        (
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        )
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

    return render_secretaria(request, 'gestao/comum/gestao_efetivos/gestao_contratual/lista.html', context, area="btm")


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_gestao_contratual_ultimo_contrato(request):
    hoje = timezone.now().date()

    pessoas_vinculadas = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        ) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")) &
        (Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV") |
         Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC")))

    pessoas_vinculadas_filter = PessoasVinculadasFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'hoje': hoje,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/comum/gestao_efetivos/gestao_contratual/ultimo_contrato.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_gestao_contratual_imprimir(request):
    hoje = timezone.now().date()

    pessoas_vinculadas = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        )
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

    return render(request, 'gestao/comum/gestao_efetivos/gestao_contratual/imprimir.html', context)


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

    return render_secretaria(request,
                  'gestao/comum/gestao_efetivos/gestao_contratual/editar.html',
                  context, area="btm")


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

    return render_secretaria(request, 'gestao/comum/gestao_efetivos/gestao_contratual/modelo_16.html', context, area="btm")


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_gestao_contratual_individual_requerimento(request, pk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)

    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
    }

    return render_secretaria(request, 'gestao/comum/gestao_efetivos/gestao_contratual/requerimento.html', context, area="btm")


### GESTÃO CONTRATUAL (NOVO) ###


def _queryset_pessoas_gestao_contratual_index():
    return (
        PessoaVinculada.objects
        .filter(
            conta_administrativa=False,
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral='Militar',
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual='Ativo',
            user__pessoa_vinculada_identificacao__em_formacao=False,
            user__pessoa_vinculada_colocacao__subunidade__isnull=False,
            user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=['BTm/CCS', 'BTm/CTm', 'BTm/CTmAp'],
            user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura__in=['RV', 'RC', 'RCE'],
        )
        .select_related(
            'user',
            'user__pessoa_vinculada_identificacao',
            'user__pessoa_vinculada_identificacao__situacao_geral',
            'user__pessoa_vinculada_identificacao__situacao_atual',
            'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
            'user__pessoa_vinculada_foto',
            'user__pessoa_vinculada_colocacao',
            'user__pessoa_vinculada_colocacao__subunidade',
        )
        .order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
        .distinct()
    )


def _queryset_pessoas_gestao_contratual_individual():
    return (
        PessoaVinculada.objects
        .filter(
            conta_administrativa=False,
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral='Militar',
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual='Ativo',
            user__pessoa_vinculada_identificacao__em_formacao=False,
            user__pessoa_vinculada_colocacao__subunidade__isnull=False,
            user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=['BTm/CCS', 'BTm/CTm', 'BTm/CTmAp'],
        )
        .select_related(
            'user',
            'user__pessoa_vinculada_identificacao',
            'user__pessoa_vinculada_identificacao__situacao_geral',
            'user__pessoa_vinculada_identificacao__situacao_atual',
            'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
            'user__pessoa_vinculada_foto',
            'user__pessoa_vinculada_colocacao',
            'user__pessoa_vinculada_colocacao__subunidade',
        )
        .order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
        .distinct()
    )


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_gestao_contratual(request, pk=None):
    subun_btm = 1

    gestao_contratual_base_url = '/gestao/btm/secretaria/gestao_efetivos/gestao_contratual/'

    pessoas = list(_queryset_pessoas_gestao_contratual_index())
    user_ids = [p.user_id for p in pessoas]

    gestoes_qs = (
        GestaoContratualMilitar.objects
        .filter(user_id__in=user_ids)
        .prefetch_related('contratos', 'contratos__intervalos')
    )

    # Recalcula para garantir que o index já mostra as datas corrigidas
    # depois das alterações na lógica dos 14/18 anos.
    for gestao in gestoes_qs:
        if gestao.data_incorporacao and gestao.regime_inicial:
            gestao.regenerar_contratos()

    # Volta a carregar depois do recalcular, para evitar contratos em cache.
    gestoes = {
        g.user_id: g
        for g in (
            GestaoContratualMilitar.objects
            .filter(user_id__in=user_ids)
            .prefetch_related('contratos', 'contratos__intervalos')
        )
    }

    linhas = []
    for pessoa in pessoas:
        gestao = gestoes.get(pessoa.user_id)
        linhas.append({
            'pessoa': pessoa,
            'gestao': gestao,
        })

    context = {
        'subun_btm': subun_btm,
        'linhas': linhas,

        'gestao_contratual_base_url': gestao_contratual_base_url,
        'gestao_contratual_titulo_modulo': 'BATALHÃO DE TRANSMISSÕES',
        'gestao_contratual_breadcrumb_modulo': 'BTm',
        'gestao_contratual_breadcrumb_modulo_url': '/gestao/btm/secretaria/',
        'gestao_contratual_breadcrumb_secretaria': 'Secretaria',
        'gestao_contratual_breadcrumb_secretaria_url': '/gestao/btm/secretaria/',
        'gestao_contratual_breadcrumb_gestao_efetivos_url': '/gestao/btm/secretaria/gestao_efetivos/',
    }

    return render(
        request,
        'gestao/comum/gestao_efetivos/gestao_contratual/index.html',
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url='/acesso_negado/')
def btm_gestao_contratual_individual(request, pk=None):
    subun_btm = 1

    gestao_contratual_base_url = '/gestao/btm/secretaria/gestao_efetivos/gestao_contratual/'

    pk = pk or request.GET.get('pk')

    pessoa = get_object_or_404(
        _queryset_pessoas_gestao_contratual_individual(),
        pk=pk
    )

    gestao, _created = GestaoContratualMilitar.objects.get_or_create(
        user=pessoa.user
    )

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'guardar_base':
            form = GestaoContratualMilitarForm(request.POST, instance=gestao)
            if form.is_valid():
                gestao = form.save()
                gestao.regenerar_contratos()

                if (
                        gestao.transita_para_rce
                        and gestao.data_inicio_rce
                        and gestao.regime_inicial in ['RV', 'RC']
                        and gestao._precisa_interrupcao_para_entrar_em_rce()
                        and not gestao._tem_interrupcao_valida_para_rce()
                ):
                    messages.warning(
                        request,
                        'A base foi guardada, mas o RCE só será gerado depois de indicar uma data de interrupção válida num contrato RV/RC anterior à data de início do RCE.'
                    )
                else:
                    messages.success(request, 'Situação contratual base guardada com sucesso.')

                return redirect(f'{gestao_contratual_base_url}individual/?pk={pessoa.pk}')

            messages.error(request, 'Existem erros no formulário base.')

        elif action == 'atualizar_contrato':
            contrato = get_object_or_404(
                ContratoMilitar.objects.select_related('gestao_contratual'),
                pk=request.POST.get('contrato_id'),
                gestao_contratual=gestao
            )

            form_contrato = ContratoMilitarForm(request.POST, instance=contrato)
            if form_contrato.is_valid():
                contrato_atualizado = form_contrato.save(commit=False)

                if (
                        contrato_atualizado.regime in ['RV', 'RC']
                        and contrato_atualizado.data_interrupcao
                        and gestao.transita_para_rce
                        and gestao.data_inicio_rce
                        and gestao.regime_inicial in ['RV', 'RC']
                        and gestao.data_inicio_rce <= contrato_atualizado.data_interrupcao
                ):
                    messages.error(
                        request,
                        'A Data de início do RCE tem de ser posterior à Data de interrupção do contrato RV/RC.'
                    )
                    return redirect(f'{gestao_contratual_base_url}individual/?pk={pessoa.pk}')

                contrato_atualizado.save()
                gestao.regenerar_contratos()

                if (
                        gestao.transita_para_rce
                        and gestao.data_inicio_rce
                        and gestao.regime_inicial in ['RV', 'RC']
                        and gestao._precisa_interrupcao_para_entrar_em_rce()
                        and not gestao._tem_interrupcao_valida_para_rce()
                ):
                    messages.warning(
                        request,
                        f'O contrato {contrato.designacao_curta} foi atualizado, mas o RCE ainda não foi gerado porque falta uma interrupção válida num RV/RC antes da data de início do RCE.'
                    )
                else:
                    messages.success(request, f'Contrato {contrato.designacao_curta} atualizado com sucesso.')

                return redirect(f'{gestao_contratual_base_url}individual/?pk={pessoa.pk}')

            messages.error(request, f'Existem erros no contrato {contrato.designacao_curta}.')
            for campo, erros in form_contrato.errors.items():
                for erro in erros:
                    messages.error(request, f'{campo}: {erro}')


        elif action == 'adicionar_intervalo':

            contrato = get_object_or_404(

                ContratoMilitar.objects.select_related('gestao_contratual').prefetch_related('intervalos'),

                pk=request.POST.get('contrato_id'),

                gestao_contratual=gestao

            )

            form_intervalo = ContratoMilitarIntervaloForm(request.POST, contrato=contrato)

            if form_intervalo.is_valid():
                intervalo = form_intervalo.save(commit=False)

                intervalo.contrato = contrato

                intervalo.save()

                gestao.regenerar_contratos()

                messages.success(request, f'Intervalo adicionado ao {contrato.designacao_curta}.')

                return redirect(f'{gestao_contratual_base_url}individual/?pk={pessoa.pk}')

            for erro in form_intervalo.non_field_errors():
                messages.error(request, erro)

            for campo, erros in form_intervalo.errors.items():

                if campo == '__all__':
                    continue

                for erro in erros:
                    messages.error(request, f'{campo}: {erro}')

            return redirect(f'{gestao_contratual_base_url}individual/?pk={pessoa.pk}')

        elif action == 'apagar_intervalo':
            intervalo = get_object_or_404(
                ContratoMilitarIntervalo.objects.select_related('contrato', 'contrato__gestao_contratual'),
                pk=request.POST.get('intervalo_id'),
                contrato__gestao_contratual=gestao
            )
            intervalo.delete()
            gestao.regenerar_contratos()
            messages.success(request, 'Intervalo removido com sucesso.')
            return redirect(f'{gestao_contratual_base_url}individual/?pk={pessoa.pk}')

        elif action == 'recalcular':
            gestao.regenerar_contratos()

            if (
                    gestao.transita_para_rce
                    and gestao.data_inicio_rce
                    and gestao.regime_inicial in ['RV', 'RC']
                    and gestao._precisa_interrupcao_para_entrar_em_rce()
                    and not gestao._tem_interrupcao_valida_para_rce()
            ):
                messages.warning(
                    request,
                    'Prognóstico recalculado. O RCE ainda não foi gerado porque falta uma interrupção válida num RV/RC antes da data de início do RCE.'
                )
            else:
                messages.success(request, 'Prognóstico contratual recalculado com sucesso.')

            return redirect(f'{gestao_contratual_base_url}individual/?pk={pessoa.pk}')

    form = GestaoContratualMilitarForm(instance=gestao)
    intervalo_form = ContratoMilitarIntervaloForm()

    contratos = (
        gestao.contratos
        .select_related('gestao_contratual')
        .prefetch_related('intervalos')
        .order_by('ordem_visualizacao', 'id')
    )

    forms_contratos = {}
    for contrato in contratos:
        if request.method == 'POST' and request.POST.get('action') == 'atualizar_contrato' and request.POST.get('contrato_id') == str(contrato.id):
            forms_contratos[contrato.id] = form_contrato
        else:
            forms_contratos[contrato.id] = ContratoMilitarForm(instance=contrato)

    context = {
        'subun_btm': subun_btm,
        'pessoa': pessoa,
        'gestao': gestao,
        'form': form,
        'contratos': contratos,
        'forms_contratos': forms_contratos,
        'intervalo_form': intervalo_form,
        'tempo_restante_global': gestao.tempo_restante_global,
        'fim_ultimo_contrato': gestao.fim_ultimo_contrato,

        'gestao_contratual_base_url': gestao_contratual_base_url,
        'gestao_contratual_titulo_modulo': 'BATALHÃO DE TRANSMISSÕES',
        'gestao_contratual_breadcrumb_modulo': 'BTm',
        'gestao_contratual_breadcrumb_modulo_url': '/gestao/btm/secretaria/',
        'gestao_contratual_breadcrumb_secretaria': 'Secretaria',
        'gestao_contratual_breadcrumb_secretaria_url': '/gestao/btm/secretaria/',
        'gestao_contratual_breadcrumb_gestao_efetivos_url': '/gestao/btm/secretaria/gestao_efetivos/',
    }
    return render(request, 'gestao/comum/gestao_efetivos/gestao_contratual/individual.html', context)
