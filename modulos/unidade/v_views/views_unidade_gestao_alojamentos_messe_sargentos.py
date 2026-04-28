from django.contrib import messages
from django.http import HttpResponseRedirect
from modulos.gestao.filters import *
from django.shortcuts import get_object_or_404, render
from modulos.unidade.decorators import *
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.unidade.forms import *
from modulos.unidade.filters import *


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_sargentos_leitura, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_messes_sargentos(request):
    hoje = timezone.now().date()
    alojamentos = AtribuicaoAlojamento.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE")) &
        Q(data_fim__gte=hoje) &
        Q(alojamento__local="MSAR")).order_by('alojamento__andar', 'alojamento__quarto')

    pessoas_vinculadas_filter = AtribuicaoAlojamentoFilter(request.GET, queryset=alojamentos)

    context = {
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
    }
    return render(request, 'unidade/gestao_alojamento/messes/sargentos/messe.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_sargentos_leitura, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_messes_sargentos_imprimir(request):
    hoje = timezone.now().date()
    alojamentos = AtribuicaoAlojamento.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE")) &
        Q(data_fim__gte=hoje) &
        Q(alojamento__local="MSAR")).order_by('alojamento__andar', 'alojamento__quarto')

    pessoas_vinculadas_filter = AtribuicaoAlojamentoFilter(request.GET, queryset=alojamentos)

    context = {
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
    }
    return render(request, 'unidade/gestao_alojamento/messes/sargentos/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_sargentos_leitura, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_messes_sargentos_global(request):
    e_global = 1
    alojamentos = AtribuicaoAlojamento.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE")) &
        Q(alojamento__local="MSAR")).order_by('alojamento__andar', 'alojamento__quarto')

    pessoas_vinculadas_filter = AtribuicaoAlojamentoFilter(request.GET, queryset=alojamentos)

    context = {
        "e_global": e_global,
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
    }
    return render(request, 'unidade/gestao_alojamento/messes/sargentos/messe.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_sargentos_leitura, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_messes_sargentos_rc(request):
    hoje = timezone.now().date()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    atribuicao = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).order_by('alojamento__quarto', 'alojamento__cama')

    q27c1 = atribuicao.filter(Q(alojamento__quarto=27) & Q(alojamento__cama=1))
    q27c2 = atribuicao.filter(Q(alojamento__quarto=27) & Q(alojamento__cama=2))
    q27c3 = atribuicao.filter(Q(alojamento__quarto=27) & Q(alojamento__cama=3))
    q28c1 = atribuicao.filter(Q(alojamento__quarto=28) & Q(alojamento__cama=1))
    q28c2 = atribuicao.filter(Q(alojamento__quarto=28) & Q(alojamento__cama=2))
    q29c1 = atribuicao.filter(Q(alojamento__quarto=29) & Q(alojamento__cama=1))
    q29c2 = atribuicao.filter(Q(alojamento__quarto=29) & Q(alojamento__cama=2))
    q30c1 = atribuicao.filter(Q(alojamento__quarto=30) & Q(alojamento__cama=1))
    q30c2 = atribuicao.filter(Q(alojamento__quarto=30) & Q(alojamento__cama=2))
    q31c1 = atribuicao.filter(Q(alojamento__quarto=31) & Q(alojamento__cama=1))
    q31c2 = atribuicao.filter(Q(alojamento__quarto=31) & Q(alojamento__cama=2))
    q32c1 = atribuicao.filter(Q(alojamento__quarto=32) & Q(alojamento__cama=1))
    q32c2 = atribuicao.filter(Q(alojamento__quarto=32) & Q(alojamento__cama=2))
    q33c1 = atribuicao.filter(Q(alojamento__quarto=33) & Q(alojamento__cama=1))
    q33c2 = atribuicao.filter(Q(alojamento__quarto=33) & Q(alojamento__cama=2))

    context = {
        "atribuicao": atribuicao,
        "pessoas_vinculadas": pessoas_vinculadas,
        "q27c1": q27c1,
        "q27c2": q27c2,
        "q27c3": q27c3,
        "q28c1": q28c1,
        "q28c2": q28c2,
        "q29c1": q29c1,
        "q29c2": q29c2,
        "q30c1": q30c1,
        "q30c2": q30c2,
        "q31c1": q31c1,
        "q31c2": q31c2,
        "q32c1": q32c1,
        "q32c2": q32c2,
        "q33c1": q33c1,
        "q33c2": q33c2,
    }

    return render(request, 'unidade/gestao_alojamento/messes/sargentos/res_chao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_sargentos_leitura, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_messes_sargentos_1a(request):
    hoje = timezone.now().date()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by(
        'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    atribuicao = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).order_by('alojamento__quarto', 'alojamento__cama')

    q41c1 = atribuicao.filter(Q(alojamento__quarto=41) & Q(alojamento__cama=1))
    q42c1 = atribuicao.filter(Q(alojamento__quarto=42) & Q(alojamento__cama=1))
    q42c2 = atribuicao.filter(Q(alojamento__quarto=42) & Q(alojamento__cama=2))
    q43c1 = atribuicao.filter(Q(alojamento__quarto=43) & Q(alojamento__cama=1))
    q43c2 = atribuicao.filter(Q(alojamento__quarto=43) & Q(alojamento__cama=2))
    q44c1 = atribuicao.filter(Q(alojamento__quarto=44) & Q(alojamento__cama=1))
    q44c2 = atribuicao.filter(Q(alojamento__quarto=44) & Q(alojamento__cama=2))
    q45c1 = atribuicao.filter(Q(alojamento__quarto=45) & Q(alojamento__cama=1))
    q45c2 = atribuicao.filter(Q(alojamento__quarto=45) & Q(alojamento__cama=2))
    q46c1 = atribuicao.filter(Q(alojamento__quarto=46) & Q(alojamento__cama=1))
    q46c2 = atribuicao.filter(Q(alojamento__quarto=46) & Q(alojamento__cama=2))
    q47c1 = atribuicao.filter(Q(alojamento__quarto=47) & Q(alojamento__cama=1))
    q47c2 = atribuicao.filter(Q(alojamento__quarto=47) & Q(alojamento__cama=2))
    q48c1 = atribuicao.filter(Q(alojamento__quarto=48) & Q(alojamento__cama=1))
    q48c2 = atribuicao.filter(Q(alojamento__quarto=48) & Q(alojamento__cama=2))
    q49c1 = atribuicao.filter(Q(alojamento__quarto=49) & Q(alojamento__cama=1))
    q49c2 = atribuicao.filter(Q(alojamento__quarto=49) & Q(alojamento__cama=2))
    q50c1 = atribuicao.filter(Q(alojamento__quarto=50) & Q(alojamento__cama=1))
    q50c2 = atribuicao.filter(Q(alojamento__quarto=50) & Q(alojamento__cama=2))
    q50c3 = atribuicao.filter(Q(alojamento__quarto=50) & Q(alojamento__cama=3))
    q51c1 = atribuicao.filter(Q(alojamento__quarto=51) & Q(alojamento__cama=1))
    q51c2 = atribuicao.filter(Q(alojamento__quarto=51) & Q(alojamento__cama=2))
    q51c3 = atribuicao.filter(Q(alojamento__quarto=51) & Q(alojamento__cama=3))
    q52c1 = atribuicao.filter(Q(alojamento__quarto=52) & Q(alojamento__cama=1))
    q52c2 = atribuicao.filter(Q(alojamento__quarto=52) & Q(alojamento__cama=2))
    q53c1 = atribuicao.filter(Q(alojamento__quarto=53) & Q(alojamento__cama=1))
    q53c2 = atribuicao.filter(Q(alojamento__quarto=53) & Q(alojamento__cama=2))
    q54c1 = atribuicao.filter(Q(alojamento__quarto=54) & Q(alojamento__cama=1))
    q54c2 = atribuicao.filter(Q(alojamento__quarto=54) & Q(alojamento__cama=2))
    q55c1 = atribuicao.filter(Q(alojamento__quarto=55) & Q(alojamento__cama=1))
    q55c2 = atribuicao.filter(Q(alojamento__quarto=55) & Q(alojamento__cama=2))
    q56c1 = atribuicao.filter(Q(alojamento__quarto=56) & Q(alojamento__cama=1))
    q56c2 = atribuicao.filter(Q(alojamento__quarto=56) & Q(alojamento__cama=2))
    q57c1 = atribuicao.filter(Q(alojamento__quarto=57) & Q(alojamento__cama=1))
    q57c2 = atribuicao.filter(Q(alojamento__quarto=57) & Q(alojamento__cama=2))
    q60c1 = atribuicao.filter(Q(alojamento__quarto=60) & Q(alojamento__cama=1))
    q60c2 = atribuicao.filter(Q(alojamento__quarto=60) & Q(alojamento__cama=2))

    context = {
        "atribuicao": atribuicao,
        "pessoas_vinculadas": pessoas_vinculadas,
        "q41c1": q41c1,
        "q42c1": q42c1,
        "q42c2": q42c2,
        "q43c1": q43c1,
        "q43c2": q43c2,
        "q44c1": q44c1,
        "q44c2": q44c2,
        "q45c1": q45c1,
        "q45c2": q45c2,
        "q46c1": q46c1,
        "q46c2": q46c2,
        "q47c1": q47c1,
        "q47c2": q47c2,
        "q48c1": q48c1,
        "q48c2": q48c2,
        "q49c1": q49c1,
        "q49c2": q49c2,
        "q50c1": q50c1,
        "q50c2": q50c2,
        "q50c3": q50c3,
        "q51c1": q51c1,
        "q51c2": q51c2,
        "q51c3": q51c3,
        "q52c1": q52c1,
        "q52c2": q52c2,
        "q53c1": q53c1,
        "q53c2": q53c2,
        "q54c1": q54c1,
        "q54c2": q54c2,
        "q55c1": q55c1,
        "q55c2": q55c2,
        "q56c1": q56c1,
        "q56c2": q56c2,
        "q57c1": q57c1,
        "q57c2": q57c2,
        "q60c1": q60c1,
        "q60c2": q60c2,
    }
    return render(request, 'unidade/gestao_alojamento/messes/sargentos/primeiro_piso.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_sargentos_escrita, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_messes_sargentos_rc_adicionar(request, pk=None):
    rc = 1
    hoje = timezone.now().date()
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    form = AtribuicaoAlojamentoMSARRCForm(request.POST or None, request.FILES or None, initial={'user': pk})

    q27c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=27) & Q(alojamento__cama=1))
    q27c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=27) & Q(alojamento__cama=2))
    q27c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=27) & Q(alojamento__cama=3))
    q28c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=28) & Q(alojamento__cama=1))
    q28c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=28) & Q(alojamento__cama=2))
    q29c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=29) & Q(alojamento__cama=1))
    q29c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=29) & Q(alojamento__cama=2))
    q30c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=30) & Q(alojamento__cama=1))
    q30c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=30) & Q(alojamento__cama=2))
    q31c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=31) & Q(alojamento__cama=1))
    q31c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=31) & Q(alojamento__cama=2))
    q32c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=32) & Q(alojamento__cama=1))
    q32c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=32) & Q(alojamento__cama=2))
    q33c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=33) & Q(alojamento__cama=1))
    q33c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=33) & Q(alojamento__cama=2))

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Alojamento adicionado com sucesso!')
        return HttpResponseRedirect(reverse("unidade_gestao_alojamentos_messes_sargentos_rc"))

    context = {
        'rc': rc,
        'form': form,
        'pessoa': pessoa,
        "q27c1": q27c1,
        "q27c2": q27c2,
        "q27c3": q27c3,
        "q28c1": q28c1,
        "q28c2": q28c2,
        "q29c1": q29c1,
        "q29c2": q29c2,
        "q30c1": q30c1,
        "q30c2": q30c2,
        "q31c1": q31c1,
        "q31c2": q31c2,
        "q32c1": q32c1,
        "q32c2": q32c2,
        "q33c1": q33c1,
        "q33c2": q33c2,
    }
    return render(request, 'unidade/gestao_alojamento/messes/sargentos/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_sargentos_escrita, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_messes_sargentos_rc_editar(request, pk=None, pkk=None):
    rc = 1
    hoje = timezone.now().date()
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    alojamento = get_object_or_404(AtribuicaoAlojamento, id=pkk)
    form = AtribuicaoAlojamentoMSARRCForm(request.POST or None, request.FILES or None, instance=alojamento)

    q27c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=27) & Q(alojamento__cama=1))
    q27c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=27) & Q(alojamento__cama=2))
    q27c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=27) & Q(alojamento__cama=3))
    q28c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=28) & Q(alojamento__cama=1))
    q28c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=28) & Q(alojamento__cama=2))
    q29c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=29) & Q(alojamento__cama=1))
    q29c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=29) & Q(alojamento__cama=2))
    q30c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=30) & Q(alojamento__cama=1))
    q30c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=30) & Q(alojamento__cama=2))
    q31c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=31) & Q(alojamento__cama=1))
    q31c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=31) & Q(alojamento__cama=2))
    q32c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=32) & Q(alojamento__cama=1))
    q32c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=32) & Q(alojamento__cama=2))
    q33c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=33) & Q(alojamento__cama=1))
    q33c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=33) & Q(alojamento__cama=2))

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Alojamento editado com sucesso!')
        return HttpResponseRedirect(reverse("unidade_gestao_alojamentos_messes_sargentos_rc"))

    context = {
        'rc': rc,
        'form': form,
        'pessoa': pessoa,
        "q27c1": q27c1,
        "q27c2": q27c2,
        "q27c3": q27c3,
        "q28c1": q28c1,
        "q28c2": q28c2,
        "q29c1": q29c1,
        "q29c2": q29c2,
        "q30c1": q30c1,
        "q30c2": q30c2,
        "q31c1": q31c1,
        "q31c2": q31c2,
        "q32c1": q32c1,
        "q32c2": q32c2,
        "q33c1": q33c1,
        "q33c2": q33c2,
    }

    return render(request, 'unidade/gestao_alojamento/messes/sargentos/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_sargentos_escrita, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_messes_sargentos_rc_apagar(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    alojamento_apagar = get_object_or_404(AtribuicaoAlojamento, user_id=pk, id=pkk).delete()

    context = {
        'pessoa': pessoa,
        'alojamento_apagar': alojamento_apagar,
    }
    return HttpResponseRedirect(reverse("unidade_gestao_alojamentos_messes_sargentos_rc"))


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_sargentos_escrita, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_messes_sargentos_1a_adicionar(request, pk=None):
    rc = 0
    hoje = timezone.now().date()
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    form = AtribuicaoAlojamentoMSAR1AForm(request.POST or None, request.FILES or None, initial={'user': pk})

    q41c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=41) & Q(alojamento__cama=1))
    q42c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=42) & Q(alojamento__cama=1))
    q42c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=42) & Q(alojamento__cama=2))
    q43c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=43) & Q(alojamento__cama=1))
    q43c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=43) & Q(alojamento__cama=2))
    q44c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=44) & Q(alojamento__cama=1))
    q44c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=44) & Q(alojamento__cama=2))
    q45c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=45) & Q(alojamento__cama=1))
    q45c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=45) & Q(alojamento__cama=2))
    q46c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=46) & Q(alojamento__cama=1))
    q46c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=46) & Q(alojamento__cama=2))
    q47c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=47) & Q(alojamento__cama=1))
    q47c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=47) & Q(alojamento__cama=2))
    q48c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=48) & Q(alojamento__cama=1))
    q48c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=48) & Q(alojamento__cama=2))
    q49c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=49) & Q(alojamento__cama=1))
    q49c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=49) & Q(alojamento__cama=2))
    q50c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=50) & Q(alojamento__cama=1))
    q50c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=50) & Q(alojamento__cama=2))
    q50c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=50) & Q(alojamento__cama=3))
    q51c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=51) & Q(alojamento__cama=1))
    q51c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=51) & Q(alojamento__cama=2))
    q51c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=51) & Q(alojamento__cama=3))
    q52c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=52) & Q(alojamento__cama=1))
    q52c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=52) & Q(alojamento__cama=2))
    q53c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=53) & Q(alojamento__cama=1))
    q53c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=53) & Q(alojamento__cama=2))
    q54c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=54) & Q(alojamento__cama=1))
    q54c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=54) & Q(alojamento__cama=2))
    q55c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=55) & Q(alojamento__cama=1))
    q55c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=55) & Q(alojamento__cama=2))
    q56c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=56) & Q(alojamento__cama=1))
    q56c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=56) & Q(alojamento__cama=2))
    q57c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=57) & Q(alojamento__cama=1))
    q57c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=57) & Q(alojamento__cama=2))
    q60c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=60) & Q(alojamento__cama=1))
    q60c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=60) & Q(alojamento__cama=2))

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Alojamento adicionado com sucesso!')
        return HttpResponseRedirect(reverse("unidade_gestao_alojamentos_messes_sargentos_1a"))

    context = {
        'rc': rc,
        'form': form,
        'pessoa': pessoa,
        "q41c1": q41c1,
        "q42c1": q42c1,
        "q42c2": q42c2,
        "q43c1": q43c1,
        "q43c2": q43c2,
        "q44c1": q44c1,
        "q44c2": q44c2,
        "q45c1": q45c1,
        "q45c2": q45c2,
        "q46c1": q46c1,
        "q46c2": q46c2,
        "q47c1": q47c1,
        "q47c2": q47c2,
        "q48c1": q48c1,
        "q48c2": q48c2,
        "q49c1": q49c1,
        "q49c2": q49c2,
        "q50c1": q50c1,
        "q50c2": q50c2,
        "q50c3": q50c3,
        "q51c1": q51c1,
        "q51c2": q51c2,
        "q51c3": q51c3,
        "q52c1": q52c1,
        "q52c2": q52c2,
        "q53c1": q53c1,
        "q53c2": q53c2,
        "q54c1": q54c1,
        "q54c2": q54c2,
        "q55c1": q55c1,
        "q55c2": q55c2,
        "q56c1": q56c1,
        "q56c2": q56c2,
        "q57c1": q57c1,
        "q57c2": q57c2,
        "q60c1": q60c1,
        "q60c2": q60c2,
    }
    return render(request, 'unidade/gestao_alojamento/messes/sargentos/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_sargentos_escrita, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_messes_sargentos_1a_editar(request, pk=None, pkk=None):
    rc = 0
    hoje = timezone.now().date()
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    alojamento = get_object_or_404(AtribuicaoAlojamento, id=pkk)
    form = AtribuicaoAlojamentoMSAR1AForm(request.POST or None, request.FILES or None, instance=alojamento)

    q41c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=41) & Q(alojamento__cama=1))
    q42c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=42) & Q(alojamento__cama=1))
    q42c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=42) & Q(alojamento__cama=2))
    q43c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=43) & Q(alojamento__cama=1))
    q43c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=43) & Q(alojamento__cama=2))
    q44c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=44) & Q(alojamento__cama=1))
    q44c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=44) & Q(alojamento__cama=2))
    q45c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=45) & Q(alojamento__cama=1))
    q45c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=45) & Q(alojamento__cama=2))
    q46c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=46) & Q(alojamento__cama=1))
    q46c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=46) & Q(alojamento__cama=2))
    q47c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=47) & Q(alojamento__cama=1))
    q47c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=47) & Q(alojamento__cama=2))
    q48c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=48) & Q(alojamento__cama=1))
    q48c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=48) & Q(alojamento__cama=2))
    q49c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=49) & Q(alojamento__cama=1))
    q49c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=49) & Q(alojamento__cama=2))
    q50c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=50) & Q(alojamento__cama=1))
    q50c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=50) & Q(alojamento__cama=2))
    q50c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=50) & Q(alojamento__cama=3))
    q51c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=51) & Q(alojamento__cama=1))
    q51c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=51) & Q(alojamento__cama=2))
    q51c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=51) & Q(alojamento__cama=3))
    q52c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=52) & Q(alojamento__cama=1))
    q52c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=52) & Q(alojamento__cama=2))
    q53c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=53) & Q(alojamento__cama=1))
    q53c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=53) & Q(alojamento__cama=2))
    q54c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=54) & Q(alojamento__cama=1))
    q54c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=54) & Q(alojamento__cama=2))
    q55c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=55) & Q(alojamento__cama=1))
    q55c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=55) & Q(alojamento__cama=2))
    q56c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=56) & Q(alojamento__cama=1))
    q56c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=56) & Q(alojamento__cama=2))
    q57c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=57) & Q(alojamento__cama=1))
    q57c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=57) & Q(alojamento__cama=2))
    q60c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=60) & Q(alojamento__cama=1))
    q60c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MSAR") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=60) & Q(alojamento__cama=2))

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Alojamento editado com sucesso!')
        return HttpResponseRedirect(reverse("unidade_gestao_alojamentos_messes_sargentos_1a"))

    context = {
        'rc': rc,
        'form': form,
        'pessoa': pessoa,
        "q41c1": q41c1,
        "q42c1": q42c1,
        "q42c2": q42c2,
        "q43c1": q43c1,
        "q43c2": q43c2,
        "q44c1": q44c1,
        "q44c2": q44c2,
        "q45c1": q45c1,
        "q45c2": q45c2,
        "q46c1": q46c1,
        "q46c2": q46c2,
        "q47c1": q47c1,
        "q47c2": q47c2,
        "q48c1": q48c1,
        "q48c2": q48c2,
        "q49c1": q49c1,
        "q49c2": q49c2,
        "q50c1": q50c1,
        "q50c2": q50c2,
        "q50c3": q50c3,
        "q51c1": q51c1,
        "q51c2": q51c2,
        "q51c3": q51c3,
        "q52c1": q52c1,
        "q52c2": q52c2,
        "q53c1": q53c1,
        "q53c2": q53c2,
        "q54c1": q54c1,
        "q54c2": q54c2,
        "q55c1": q55c1,
        "q55c2": q55c2,
        "q56c1": q56c1,
        "q56c2": q56c2,
        "q57c1": q57c1,
        "q57c2": q57c2,
        "q60c1": q60c1,
        "q60c2": q60c2,
    }
    return render(request, 'unidade/gestao_alojamento/messes/sargentos/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_sargentos_escrita, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_messes_sargentos_apagar(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    alojamento_apagar = get_object_or_404(AtribuicaoAlojamento, user_id=pk, id=pkk).delete()

    context = {
        'pessoa': pessoa,
        'alojamento_apagar': alojamento_apagar,
    }
    return HttpResponseRedirect(reverse("unidade_gestao_alojamentos_messes_sargentos"))


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_sargentos_escrita, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_messes_sargentos_1a_apagar(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    alojamento_apagar = get_object_or_404(AtribuicaoAlojamento, user_id=pk, id=pkk).delete()

    context = {
        'pessoa': pessoa,
        'alojamento_apagar': alojamento_apagar,
    }
    return HttpResponseRedirect(reverse("unidade_gestao_alojamentos_messes_sargentos_1a"))
