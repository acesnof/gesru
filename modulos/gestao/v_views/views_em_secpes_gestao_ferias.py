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


# GESTÃO

# COLETIVO - GESTÃO DE LICENÇA PARA FÉRIAS

# Secretaria  - Situações Diárias - Coletivo - Gestão - Licenças Para Férias

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_gestao_ferias_atribuicao_dias(request):
    ano = request.GET.get('ano')

    if ano != '' and ano is not None:
        ano_total = datetime.datetime.strptime(ano, "%Y")
        ano_escolhido = ano_total.year
    else:
        ano_escolhido = timezone.now().year
        ano_total = timezone.now().year

    if ano != '' and ano is not None:
        ano_escolhido_limpo = ano
    else:
        ano_escolhido_limpo = timezone.now().year

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    dias_ferias_anuais = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(ano=ano_escolhido_limpo)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    ano_atual = ano_escolhido
    int_ano_escolhido = int(ano_atual)

    agora = timezone.now()

    context = {
        'ano_total': ano_total,
        'ano_escolhido': ano_escolhido,
        'ano_atual': ano_atual,
        'agora': agora,
        'pessoas_vinculadas': pessoas_vinculadas,
        'dias_ferias_anuais': dias_ferias_anuais,
        'int_ano_escolhido': int_ano_escolhido,
    }

    return render(request, 'gestao/em/secpes/pessoal/situacoes_diarias/gestao/coletivo/situacao/licenca/ferias/atribuicao_dias.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_gestao_ferias_resumo(request):
    ano = request.GET.get('ano')

    if ano != '' and ano is not None:
        ano_total = datetime.datetime.strptime(ano, "%Y")
        ano_escolhido = ano_total.year
    else:
        ano_escolhido = timezone.now().year
        ano_total = timezone.now().year

    if ano != '' and ano is not None:
        ano_escolhido_limpo = ano
    else:
        ano_escolhido_limpo = timezone.now().year

    dias_ferias_anuais = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
        Q(ano=ano_escolhido_limpo)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    ano_atual = ano_escolhido

    agora = timezone.now()

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=dias_ferias_anuais)

    context = {
        'ano_total': ano_total,
        'ano_escolhido': ano_escolhido,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'ano_atual': ano_atual,
        'agora': agora,
    }

    return render(request, 'gestao/em/secpes/pessoal/situacoes_diarias/gestao/coletivo/situacao/licenca/ferias/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_gestao_ferias_resumo_erros(request):
    subunidade = request.GET.get('subunidade_rtm_v2')
    organico = request.GET.get('estado_maior')
    ano = request.GET.get('ano')

    if ano != '' and ano is not None:
        ano_total = datetime.datetime.strptime(ano, "%Y")
        ano_escolhido = ano_total.year
    else:
        ano_escolhido = timezone.now().year
        ano_total = timezone.now().year

    if ano != '' and ano is not None:
        ano_escolhido_limpo = ano
    else:
        ano_escolhido_limpo = timezone.now().year

    dias_ferias_anuais = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(ano=ano_escolhido_limpo)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    ano_atual = ano_escolhido

    agora = timezone.now()

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=dias_ferias_anuais)

    context = {
        'ano_total': ano_total,
        'ano_escolhido': ano_escolhido,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'ano_atual': ano_atual,
        'agora': agora,
        'subunidade': subunidade,
        'organico': organico,
    }

    return render(request, 'gestao/em/secpes/pessoal/situacoes_diarias/gestao/coletivo/situacao/licenca/ferias/lista_erros.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_gestao_ferias_resumo_imprimir(request):
    ano = request.GET.get('ano')

    if ano != '' and ano is not None:
        ano_total = datetime.datetime.strptime(ano, "%Y")
        ano_escolhido = ano_total.year
    else:
        ano_escolhido = timezone.now().year
        ano_total = timezone.now().year

    if ano != '' and ano is not None:
        ano_escolhido_limpo = ano
    else:
        ano_escolhido_limpo = timezone.now().year

    dias_ferias_anuais = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(ano=ano_escolhido_limpo)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    ano_atual = ano_escolhido

    agora = timezone.now()

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=dias_ferias_anuais)

    context = {
        'ano_total': ano_total,
        'ano_escolhido': ano_escolhido,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'ano_atual': ano_atual,
        'agora': agora,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/coletivo/situacao/licenca/ferias/imprimir.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_gestao_ferias_resumo_imprimir_gozadas(request):
    ano = request.GET.get('ano')

    if ano != '' and ano is not None:
        ano_total = datetime.datetime.strptime(ano, "%Y")
        ano_escolhido = ano_total.year
    else:
        ano_escolhido = timezone.now().year
        ano_total = timezone.now().year

    if ano != '' and ano is not None:
        ano_escolhido_limpo = ano
    else:
        ano_escolhido_limpo = timezone.now().year

    dias_ferias_anuais = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(ano=ano_escolhido_limpo)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    ano_atual = ano_escolhido

    agora = timezone.now()

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=dias_ferias_anuais)

    context = {
        'ano_total': ano_total,
        'ano_escolhido': ano_escolhido,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'ano_atual': ano_atual,
        'agora': agora,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/coletivo/situacao/licenca/ferias/imprimir_gozadas.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_gestao_ferias_resumo_imprimir_nao_gozadas(request):
    ano = request.GET.get('ano')

    if ano != '' and ano is not None:
        ano_total = datetime.datetime.strptime(ano, "%Y")
        ano_escolhido = ano_total.year
    else:
        ano_escolhido = timezone.now().year
        ano_total = timezone.now().year

    if ano != '' and ano is not None:
        ano_escolhido_limpo = ano
    else:
        ano_escolhido_limpo = timezone.now().year

    dias_ferias_anuais = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(ano=ano_escolhido_limpo)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    ano_atual = ano_escolhido

    agora = timezone.now()

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=dias_ferias_anuais)

    context = {
        'ano_total': ano_total,
        'ano_escolhido': ano_escolhido,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'ano_atual': ano_atual,
        'agora': agora,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/coletivo/situacao/licenca/ferias/imprimir_nao_gozadas.html',
                  context)


# Situações Diárias - Gestão Férias - Indicações
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_gestao_ferias_indicacoes(request):
    indicacoes = IndicacoesParaMarcarFerias.objects.filter(
        Q(subunidade__abreviatura="CCS")
        &
        Q(data_inicio__year=timezone.now().year)
    )

    context = {
        'indicacoes': indicacoes,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/coletivo/situacao/licenca/ferias/indicacoes.html',
                  context)


# Situações Diárias - Gestão Férias - Indicações - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_gestao_ferias_indicacoes_adicionar(request):
    form = IndicacoesParaMarcarFeriasBTmCTmApForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Instrução adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_gestao_ferias_indicacoes"))

    context = {
        "form": form,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/coletivo/situacao/licenca/ferias/indicacoes_adicionar.html',
                  context)


# Situações Diárias - Gestão Férias - Indicações - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_gestao_ferias_indicacoes_editar(request, pk=None):
    indicacao = get_object_or_404(IndicacoesParaMarcarFerias, id=pk)
    form = IndicacoesParaMarcarFeriasBTmCTmApForm(request.POST or None, request.FILES or None, instance=indicacao)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Instrução editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_gestao_ferias_indicacoes"))

    context = {
        "form": form,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/coletivo/situacao/licenca/ferias/indicacoes_editar.html',
                  context)


# Situações Diárias - Gestão Férias - Indicações - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_gestao_ferias_indicacoes_apagar(request, pk=None):
    indicacao = get_object_or_404(IndicacoesParaMarcarFerias, id=pk)
    if request.method == 'POST':
        indicacao.delete()
        messages.success(request, 'Indicação apagada com sucesso!')

        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_gestao_ferias_indicacoes"))
    else:
        context = {
            "indicacao": indicacao,
        }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/coletivo/situacao/licenca/ferias/indicacoes_apagar.html',
                  context)


# PLANEAMENTO DE FERIAS - INTERVALOS
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_planeamento_ferias_intervalos(request):
    field_name_minimo_graduados = 'minimo_graduados'
    obj_minimo_graduados = GestaoEfetivosPlaneamentoFeriasThresholds.objects.first()
    field_object_minimo_graduados = GestaoEfetivosPlaneamentoFeriasThresholds._meta.get_field(field_name_minimo_graduados)
    minimo_graduados = field_object_minimo_graduados.value_from_object(obj_minimo_graduados)

    field_name_minimo_pracas = 'minimo_pracas'
    obj_minimo_pracas = GestaoEfetivosPlaneamentoFeriasThresholds.objects.first()
    field_object_minimo_pracas = GestaoEfetivosPlaneamentoFeriasThresholds._meta.get_field(field_name_minimo_pracas)
    minimo_pracas = field_object_minimo_pracas.value_from_object(obj_minimo_pracas)

    intervalos = IntrevaloParaMarcarFerias.objects.all()
    estado_controlo_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)
    form = ControloMarcacaoFeriasForm(request.POST or None, request.FILES or None, instance=estado_controlo_ferias)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_planeamento_ferias_intervalos"))

    context = {
        'estado_controlo_ferias': estado_controlo_ferias,
        'intervalos': intervalos,
        'form': form,
        'minimo_graduados': minimo_graduados,
        'minimo_pracas': minimo_pracas,
    }
    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/coletivo/planeamento_ferias/intervalos.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_planeamento_ferias_intervalos_adicionar(request):
    form = IntrevaloParaMarcarFeriasForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Intervalo adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_planeamento_ferias_intervalos"))

    context = {
        "form": form,
    }
    return render(request, 'gestao/em/secpes/pessoal/situacoes_diarias/gestao/coletivo/planeamento_ferias/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_planeamento_ferias_intervalos_editar(request, pk=None):
    intervalo = get_object_or_404(IntrevaloParaMarcarFerias, id=pk)

    form = IntrevaloParaMarcarFeriasForm(request.POST or None, request.FILES or None, instance=intervalo)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Intervalo editado com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_planeamento_ferias_intervalos"))

    context = {
        "form": form,
    }
    return render(request, 'gestao/em/secpes/pessoal/situacoes_diarias/gestao/coletivo/planeamento_ferias/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_planeamento_ferias_percentagens_editar(request):
    percentagens = get_object_or_404(GestaoEfetivosPlaneamentoFeriasThresholds, id=1)

    form = GestaoEfetivosPlaneamentoFeriasThresholdsForm(request.POST or None, request.FILES or None, instance=percentagens)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, '')
        return HttpResponseRedirect(
            reverse("em_secpes_situacoes_diarias_planeamento_ferias_intervalos"))

    context = {
        "form": form,
    }
    return render(request, 'gestao/em/secpes/pessoal/situacoes_diarias/gestao/coletivo/planeamento_ferias/percentagens_editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_planeamento_ferias_intervalos_apagar(request, pk=None):
    if pk is not None:
        get_object_or_404(IntrevaloParaMarcarFerias, id=pk).delete()
        messages.success(request, 'Intervalo apagado com sucesso!')
    return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_planeamento_ferias_intervalos"))


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_gestao_ferias_resumo_imprimir(request):
    ano = request.GET.get('ano')

    if ano != '' and ano is not None:
        ano_total = datetime.datetime.strptime(ano, "%Y")
        ano_escolhido = ano_total.year
        ano_escolhido_limpo = ano
    else:
        ano_escolhido = timezone.now().year
        ano_total = timezone.now().year
        ano_escolhido_limpo = timezone.now().year

    dias_ferias_anuais = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(ano=ano_escolhido_limpo)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    ano_atual = ano_escolhido

    agora = timezone.now()

    ano_agora = int(timezone.now().year)

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=dias_ferias_anuais)

    context = {
        'ano_total': ano_total,
        'ano_escolhido': ano_escolhido,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'ano_atual': ano_atual,
        'ano_agora': ano_agora,
        'agora': agora,
        'ano_escolhido_limpo': ano_escolhido_limpo,
    }

    return render(request, 'gestao/em/secpes/pessoal/situacoes_diarias/gestao/coletivo/situacao/licenca/ferias/resumo_imprimir.html', context)
