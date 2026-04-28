from django.contrib import messages
from django.http import HttpResponseRedirect
from modulos.gestao.filters import *
from django.shortcuts import get_object_or_404, render
from modulos.unidade.decorators import *
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.unidade.forms import *
from modulos.unidade.filters import *


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_oficiais_leitura, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_casernas_n8(request):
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
        Q(alojamento__local="CNR8")).order_by('alojamento__andar', 'alojamento__quarto')

    pessoas_vinculadas_filter = AtribuicaoAlojamentoFilter(request.GET, queryset=alojamentos)

    context = {
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
    }
    return render(request, 'unidade/gestao_alojamento/casernas/n8/caserna.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_oficiais_leitura, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_casernas_n8_imprimir(request):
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
        Q(alojamento__local="CNR8")).order_by('alojamento__andar', 'alojamento__quarto')

    pessoas_vinculadas_filter = AtribuicaoAlojamentoFilter(request.GET, queryset=alojamentos)

    context = {
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
    }
    return render(request, 'unidade/gestao_alojamento/casernas/n8/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_oficiais_leitura, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_casernas_n8_global(request):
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
        Q(alojamento__local="CNR8")).order_by('alojamento__andar', 'alojamento__quarto')

    pessoas_vinculadas_filter = AtribuicaoAlojamentoFilter(request.GET, queryset=alojamentos)

    context = {
        "e_global": e_global,
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
    }
    return render(request, 'unidade/gestao_alojamento/casernas/n8/caserna.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_oficiais_leitura, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_casernas_n8_ocupacao(request):
    hoje = timezone.now().date()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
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
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).order_by('alojamento__quarto', 'alojamento__cama')
    
    q01c1 = atribuicao.filter(Q(alojamento__quarto="01") & Q(alojamento__cama=1))
    q01c2 = atribuicao.filter(Q(alojamento__quarto="01") & Q(alojamento__cama=2))
    q01c3 = atribuicao.filter(Q(alojamento__quarto="01") & Q(alojamento__cama=3))
    q01c4 = atribuicao.filter(Q(alojamento__quarto="01") & Q(alojamento__cama=4))
    q01c5 = atribuicao.filter(Q(alojamento__quarto="01") & Q(alojamento__cama=5))
    q01c6 = atribuicao.filter(Q(alojamento__quarto="01") & Q(alojamento__cama=6))
    q01c7 = atribuicao.filter(Q(alojamento__quarto="01") & Q(alojamento__cama=7))
    q01c8 = atribuicao.filter(Q(alojamento__quarto="01") & Q(alojamento__cama=8))
    q02c1 = atribuicao.filter(Q(alojamento__quarto="02") & Q(alojamento__cama=1))
    q02c2 = atribuicao.filter(Q(alojamento__quarto="02") & Q(alojamento__cama=2))
    q02c3 = atribuicao.filter(Q(alojamento__quarto="02") & Q(alojamento__cama=3))
    q02c4 = atribuicao.filter(Q(alojamento__quarto="02") & Q(alojamento__cama=4))
    q02c5 = atribuicao.filter(Q(alojamento__quarto="02") & Q(alojamento__cama=5))
    q02c6 = atribuicao.filter(Q(alojamento__quarto="02") & Q(alojamento__cama=6))
    q02c7 = atribuicao.filter(Q(alojamento__quarto="02") & Q(alojamento__cama=7))
    q02c8 = atribuicao.filter(Q(alojamento__quarto="02") & Q(alojamento__cama=8))
    q03c1 = atribuicao.filter(Q(alojamento__quarto="03") & Q(alojamento__cama=1))
    q03c2 = atribuicao.filter(Q(alojamento__quarto="03") & Q(alojamento__cama=2))
    q03c3 = atribuicao.filter(Q(alojamento__quarto="03") & Q(alojamento__cama=3))
    q03c4 = atribuicao.filter(Q(alojamento__quarto="03") & Q(alojamento__cama=4))
    q03c5 = atribuicao.filter(Q(alojamento__quarto="03") & Q(alojamento__cama=5))
    q03c6 = atribuicao.filter(Q(alojamento__quarto="03") & Q(alojamento__cama=6))
    q03c7 = atribuicao.filter(Q(alojamento__quarto="03") & Q(alojamento__cama=7))
    q03c8 = atribuicao.filter(Q(alojamento__quarto="03") & Q(alojamento__cama=8))
    q04c1 = atribuicao.filter(Q(alojamento__quarto="04") & Q(alojamento__cama=1))
    q04c2 = atribuicao.filter(Q(alojamento__quarto="04") & Q(alojamento__cama=2))
    q04c3 = atribuicao.filter(Q(alojamento__quarto="04") & Q(alojamento__cama=3))
    q04c4 = atribuicao.filter(Q(alojamento__quarto="04") & Q(alojamento__cama=4))
    q04c5 = atribuicao.filter(Q(alojamento__quarto="04") & Q(alojamento__cama=5))
    q04c6 = atribuicao.filter(Q(alojamento__quarto="04") & Q(alojamento__cama=6))
    q04c7 = atribuicao.filter(Q(alojamento__quarto="04") & Q(alojamento__cama=7))
    q04c8 = atribuicao.filter(Q(alojamento__quarto="04") & Q(alojamento__cama=8))
    q05c1 = atribuicao.filter(Q(alojamento__quarto="05") & Q(alojamento__cama=1))
    q05c2 = atribuicao.filter(Q(alojamento__quarto="05") & Q(alojamento__cama=2))
    q05c3 = atribuicao.filter(Q(alojamento__quarto="05") & Q(alojamento__cama=3))
    q05c4 = atribuicao.filter(Q(alojamento__quarto="05") & Q(alojamento__cama=4))
    q05c5 = atribuicao.filter(Q(alojamento__quarto="05") & Q(alojamento__cama=5))
    q05c6 = atribuicao.filter(Q(alojamento__quarto="05") & Q(alojamento__cama=6))
    q05c7 = atribuicao.filter(Q(alojamento__quarto="05") & Q(alojamento__cama=7))
    q05c8 = atribuicao.filter(Q(alojamento__quarto="05") & Q(alojamento__cama=8))
    q06c1 = atribuicao.filter(Q(alojamento__quarto="06") & Q(alojamento__cama=1))
    q06c2 = atribuicao.filter(Q(alojamento__quarto="06") & Q(alojamento__cama=2))
    q06c3 = atribuicao.filter(Q(alojamento__quarto="06") & Q(alojamento__cama=3))
    q06c4 = atribuicao.filter(Q(alojamento__quarto="06") & Q(alojamento__cama=4))
    q06c5 = atribuicao.filter(Q(alojamento__quarto="06") & Q(alojamento__cama=5))
    q06c6 = atribuicao.filter(Q(alojamento__quarto="06") & Q(alojamento__cama=6))
    q06c7 = atribuicao.filter(Q(alojamento__quarto="06") & Q(alojamento__cama=7))
    q06c8 = atribuicao.filter(Q(alojamento__quarto="06") & Q(alojamento__cama=8))
    q07c1 = atribuicao.filter(Q(alojamento__quarto="07") & Q(alojamento__cama=1))
    q07c2 = atribuicao.filter(Q(alojamento__quarto="07") & Q(alojamento__cama=2))
    q07c3 = atribuicao.filter(Q(alojamento__quarto="07") & Q(alojamento__cama=3))
    q07c4 = atribuicao.filter(Q(alojamento__quarto="07") & Q(alojamento__cama=4))
    q07c5 = atribuicao.filter(Q(alojamento__quarto="07") & Q(alojamento__cama=5))
    q07c6 = atribuicao.filter(Q(alojamento__quarto="07") & Q(alojamento__cama=6))
    q07c7 = atribuicao.filter(Q(alojamento__quarto="07") & Q(alojamento__cama=7))
    q07c8 = atribuicao.filter(Q(alojamento__quarto="07") & Q(alojamento__cama=8))
    q08c1 = atribuicao.filter(Q(alojamento__quarto="08") & Q(alojamento__cama=1))
    q08c2 = atribuicao.filter(Q(alojamento__quarto="08") & Q(alojamento__cama=2))
    q08c3 = atribuicao.filter(Q(alojamento__quarto="08") & Q(alojamento__cama=3))
    q08c4 = atribuicao.filter(Q(alojamento__quarto="08") & Q(alojamento__cama=4))
    q08c5 = atribuicao.filter(Q(alojamento__quarto="08") & Q(alojamento__cama=5))
    q08c6 = atribuicao.filter(Q(alojamento__quarto="08") & Q(alojamento__cama=6))
    q08c7 = atribuicao.filter(Q(alojamento__quarto="08") & Q(alojamento__cama=7))
    q08c8 = atribuicao.filter(Q(alojamento__quarto="08") & Q(alojamento__cama=8))
    q09c1 = atribuicao.filter(Q(alojamento__quarto="09") & Q(alojamento__cama=1))
    q09c2 = atribuicao.filter(Q(alojamento__quarto="09") & Q(alojamento__cama=2))
    q09c3 = atribuicao.filter(Q(alojamento__quarto="09") & Q(alojamento__cama=3))
    q09c4 = atribuicao.filter(Q(alojamento__quarto="09") & Q(alojamento__cama=4))
    q09c5 = atribuicao.filter(Q(alojamento__quarto="09") & Q(alojamento__cama=5))
    q09c6 = atribuicao.filter(Q(alojamento__quarto="09") & Q(alojamento__cama=6))
    q09c7 = atribuicao.filter(Q(alojamento__quarto="09") & Q(alojamento__cama=7))
    q09c8 = atribuicao.filter(Q(alojamento__quarto="09") & Q(alojamento__cama=8))
    q09c9 = atribuicao.filter(Q(alojamento__quarto="09") & Q(alojamento__cama=9))
    q09c10 = atribuicao.filter(Q(alojamento__quarto="09") & Q(alojamento__cama=10))
    q09c11 = atribuicao.filter(Q(alojamento__quarto="09") & Q(alojamento__cama=11))
    q09c12 = atribuicao.filter(Q(alojamento__quarto="09") & Q(alojamento__cama=12))
    q10c1 = atribuicao.filter(Q(alojamento__quarto=10) & Q(alojamento__cama=1))
    q10c2 = atribuicao.filter(Q(alojamento__quarto=10) & Q(alojamento__cama=2))
    q10c3 = atribuicao.filter(Q(alojamento__quarto=10) & Q(alojamento__cama=3))
    q10c4 = atribuicao.filter(Q(alojamento__quarto=10) & Q(alojamento__cama=4))
    q10c5 = atribuicao.filter(Q(alojamento__quarto=10) & Q(alojamento__cama=5))
    q10c6 = atribuicao.filter(Q(alojamento__quarto=10) & Q(alojamento__cama=6))
    q10c7 = atribuicao.filter(Q(alojamento__quarto=10) & Q(alojamento__cama=7))
    q10c8 = atribuicao.filter(Q(alojamento__quarto=10) & Q(alojamento__cama=8))
    q10c9 = atribuicao.filter(Q(alojamento__quarto=10) & Q(alojamento__cama=9))
    q10c10 = atribuicao.filter(Q(alojamento__quarto=10) & Q(alojamento__cama=10))

    context = {
        "atribuicao": atribuicao,
        "pessoas_vinculadas": pessoas_vinculadas,
        "q01c1": q01c1,
        "q01c2": q01c2,
        "q01c3": q01c3,
        "q01c4": q01c4,
        "q01c5": q01c5,
        "q01c6": q01c6,
        "q01c7": q01c7,
        "q01c8": q01c8,
        "q02c1": q02c1,
        "q02c2": q02c2,
        "q02c3": q02c3,
        "q02c4": q02c4,
        "q02c5": q02c5,
        "q02c6": q02c6,
        "q02c7": q02c7,
        "q02c8": q02c8,
        "q03c1": q03c1,
        "q03c2": q03c2,
        "q03c3": q03c3,
        "q03c4": q03c4,
        "q03c5": q03c5,
        "q03c6": q03c6,
        "q03c7": q03c7,
        "q03c8": q03c8,
        "q04c1": q04c1,
        "q04c2": q04c2,
        "q04c3": q04c3,
        "q04c4": q04c4,
        "q04c5": q04c5,
        "q04c6": q04c6,
        "q04c7": q04c7,
        "q04c8": q04c8,
        "q05c1": q05c1,
        "q05c2": q05c2,
        "q05c3": q05c3,
        "q05c4": q05c4,
        "q05c5": q05c5,
        "q05c6": q05c6,
        "q05c7": q05c7,
        "q05c8": q05c8,
        "q06c1": q06c1,
        "q06c2": q06c2,
        "q06c3": q06c3,
        "q06c4": q06c4,
        "q06c5": q06c5,
        "q06c6": q06c6,
        "q06c7": q06c7,
        "q06c8": q06c8,
        "q07c1": q07c1,
        "q07c2": q07c2,
        "q07c3": q07c3,
        "q07c4": q07c4,
        "q07c5": q07c5,
        "q07c6": q07c6,
        "q07c7": q07c7,
        "q07c8": q07c8,
        "q08c1": q08c1,
        "q08c2": q08c2,
        "q08c3": q08c3,
        "q08c4": q08c4,
        "q08c5": q08c5,
        "q08c6": q08c6,
        "q08c7": q08c7,
        "q08c8": q08c8,
        "q09c1": q09c1,
        "q09c2": q09c2,
        "q09c3": q09c3,
        "q09c4": q09c4,
        "q09c5": q09c5,
        "q09c6": q09c6,
        "q09c7": q09c7,
        "q09c8": q09c8,
        "q09c9": q09c9,
        "q09c10": q09c10,
        "q09c11": q09c11,
        "q09c12": q09c12,
        "q10c1": q10c1,
        "q10c2": q10c2,
        "q10c3": q10c3,
        "q10c4": q10c4,
        "q10c5": q10c5,
        "q10c6": q10c6,
        "q10c7": q10c7,
        "q10c8": q10c8,
        "q10c9": q10c9,
        "q10c10": q10c10,
    }

    return render(request, 'unidade/gestao_alojamento/casernas/n8/ocupacao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_oficiais_escrita, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_casernas_n8_ocupacao_adicionar(request, pk=None):
    rc = 1
    hoje = timezone.now().date()
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    form = AtribuicaoAlojamentoCNR8Form(request.POST or None, request.FILES or None, initial={'user': pk})

    q01c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="01") & Q(alojamento__cama=1))
    q01c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="01") & Q(alojamento__cama=2))
    q01c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="01") & Q(alojamento__cama=3))
    q01c4 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="01") & Q(alojamento__cama=4))
    q01c5 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="01") & Q(alojamento__cama=5))
    q01c6 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="01") & Q(alojamento__cama=6))
    q01c7 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="01") & Q(alojamento__cama=7))
    q01c8 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="01") & Q(alojamento__cama=8))
    q02c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="02") & Q(alojamento__cama=1))
    q02c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="02") & Q(alojamento__cama=2))
    q02c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="02") & Q(alojamento__cama=3))
    q02c4 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="02") & Q(alojamento__cama=4))
    q02c5 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="02") & Q(alojamento__cama=5))
    q02c6 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="02") & Q(alojamento__cama=6))
    q02c7 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="02") & Q(alojamento__cama=7))
    q02c8 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="02") & Q(alojamento__cama=8))
    q03c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="03") & Q(alojamento__cama=1))
    q03c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="03") & Q(alojamento__cama=2))
    q03c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="03") & Q(alojamento__cama=3))
    q03c4 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="03") & Q(alojamento__cama=4))
    q03c5 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="03") & Q(alojamento__cama=5))
    q03c6 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="03") & Q(alojamento__cama=6))
    q03c7 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="03") & Q(alojamento__cama=7))
    q03c8 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="03") & Q(alojamento__cama=8))
    q04c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="04") & Q(alojamento__cama=1))
    q04c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="04") & Q(alojamento__cama=2))
    q04c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="04") & Q(alojamento__cama=3))
    q04c4 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="04") & Q(alojamento__cama=4))
    q04c5 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="04") & Q(alojamento__cama=5))
    q04c6 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="04") & Q(alojamento__cama=6))
    q04c7 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="04") & Q(alojamento__cama=7))
    q04c8 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="04") & Q(alojamento__cama=8))
    q05c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="05") & Q(alojamento__cama=1))
    q05c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="05") & Q(alojamento__cama=2))
    q05c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="05") & Q(alojamento__cama=3))
    q05c4 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="05") & Q(alojamento__cama=4))
    q05c5 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="05") & Q(alojamento__cama=5))
    q05c6 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="05") & Q(alojamento__cama=6))
    q05c7 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="05") & Q(alojamento__cama=7))
    q05c8 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="05") & Q(alojamento__cama=8))
    q06c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="06") & Q(alojamento__cama=1))
    q06c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="06") & Q(alojamento__cama=2))
    q06c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="06") & Q(alojamento__cama=3))
    q06c4 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="06") & Q(alojamento__cama=4))
    q06c5 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="06") & Q(alojamento__cama=5))
    q06c6 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="06") & Q(alojamento__cama=6))
    q06c7 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="06") & Q(alojamento__cama=7))
    q06c8 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="06") & Q(alojamento__cama=8))
    q07c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="07") & Q(alojamento__cama=1))
    q07c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="07") & Q(alojamento__cama=2))
    q07c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="07") & Q(alojamento__cama=3))
    q07c4 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="07") & Q(alojamento__cama=4))
    q07c5 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="07") & Q(alojamento__cama=5))
    q07c6 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="07") & Q(alojamento__cama=6))
    q07c7 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="07") & Q(alojamento__cama=7))
    q07c8 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="07") & Q(alojamento__cama=8))
    q08c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="08") & Q(alojamento__cama=1))
    q08c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="08") & Q(alojamento__cama=2))
    q08c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="08") & Q(alojamento__cama=3))
    q08c4 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="08") & Q(alojamento__cama=4))
    q08c5 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="08") & Q(alojamento__cama=5))
    q08c6 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="08") & Q(alojamento__cama=6))
    q08c7 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="08") & Q(alojamento__cama=7))
    q08c8 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="08") & Q(alojamento__cama=8))
    q09c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=1))
    q09c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=2))
    q09c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=3))
    q09c4 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=4))
    q09c5 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=5))
    q09c6 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=6))
    q09c7 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=7))
    q09c8 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=8))
    q09c9 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=9))
    q09c10 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=10))
    q09c11 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=11))
    q09c12 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=12))
    q10c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=10) & Q(alojamento__cama=1))
    q10c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=10) & Q(alojamento__cama=2))
    q10c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=10) & Q(alojamento__cama=3))
    q10c4 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=10) & Q(alojamento__cama=4))
    q10c5 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=10) & Q(alojamento__cama=5))
    q10c6 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=10) & Q(alojamento__cama=6))
    q10c7 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=10) & Q(alojamento__cama=7))
    q10c8 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=10) & Q(alojamento__cama=8))
    q10c9 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=10) & Q(alojamento__cama=9))
    q10c10 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=10) & Q(alojamento__cama=10))

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Alojamento adicionado com sucesso!')
        return HttpResponseRedirect(reverse("unidade_gestao_alojamentos_casernas_n8_ocupacao"))

    context = {
        'rc': rc,
        'form': form,
        'pessoa': pessoa,
        "q01c1": q01c1,
        "q01c2": q01c2,
        "q01c3": q01c3,
        "q01c4": q01c4,
        "q01c5": q01c5,
        "q01c6": q01c6,
        "q01c7": q01c7,
        "q01c8": q01c8,
        "q02c1": q02c1,
        "q02c2": q02c2,
        "q02c3": q02c3,
        "q02c4": q02c4,
        "q02c5": q02c5,
        "q02c6": q02c6,
        "q02c7": q02c7,
        "q02c8": q02c8,
        "q03c1": q03c1,
        "q03c2": q03c2,
        "q03c3": q03c3,
        "q03c4": q03c4,
        "q03c5": q03c5,
        "q03c6": q03c6,
        "q03c7": q03c7,
        "q03c8": q03c8,
        "q04c1": q04c1,
        "q04c2": q04c2,
        "q04c3": q04c3,
        "q04c4": q04c4,
        "q04c5": q04c5,
        "q04c6": q04c6,
        "q04c7": q04c7,
        "q04c8": q04c8,
        "q05c1": q05c1,
        "q05c2": q05c2,
        "q05c3": q05c3,
        "q05c4": q05c4,
        "q05c5": q05c5,
        "q05c6": q05c6,
        "q05c7": q05c7,
        "q05c8": q05c8,
        "q06c1": q06c1,
        "q06c2": q06c2,
        "q06c3": q06c3,
        "q06c4": q06c4,
        "q06c5": q06c5,
        "q06c6": q06c6,
        "q06c7": q06c7,
        "q06c8": q06c8,
        "q07c1": q07c1,
        "q07c2": q07c2,
        "q07c3": q07c3,
        "q07c4": q07c4,
        "q07c5": q07c5,
        "q07c6": q07c6,
        "q07c7": q07c7,
        "q07c8": q07c8,
        "q08c1": q08c1,
        "q08c2": q08c2,
        "q08c3": q08c3,
        "q08c4": q08c4,
        "q08c5": q08c5,
        "q08c6": q08c6,
        "q08c7": q08c7,
        "q08c8": q08c8,
        "q09c1": q09c1,
        "q09c2": q09c2,
        "q09c3": q09c3,
        "q09c4": q09c4,
        "q09c5": q09c5,
        "q09c6": q09c6,
        "q09c7": q09c7,
        "q09c8": q09c8,
        "q09c9": q09c9,
        "q09c10": q09c10,
        "q09c11": q09c11,
        "q09c12": q09c12,
        "q10c1": q10c1,
        "q10c2": q10c2,
        "q10c3": q10c3,
        "q10c4": q10c4,
        "q10c5": q10c5,
        "q10c6": q10c6,
        "q10c7": q10c7,
        "q10c8": q10c8,
        "q10c9": q10c9,
        "q10c10": q10c10,
    }
    return render(request, 'unidade/gestao_alojamento/casernas/n8/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_oficiais_escrita, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_casernas_n8_ocupacao_editar(request, pk=None, pkk=None):
    rc = 1
    hoje = timezone.now().date()
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    alojamento = get_object_or_404(AtribuicaoAlojamento, id=pkk)
    form = AtribuicaoAlojamentoCNR8Form(request.POST or None, request.FILES or None, instance=alojamento)

    q01c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="01") & Q(alojamento__cama=1))
    q01c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="01") & Q(alojamento__cama=2))
    q01c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="01") & Q(alojamento__cama=3))
    q01c4 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="01") & Q(alojamento__cama=4))
    q01c5 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="01") & Q(alojamento__cama=5))
    q01c6 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="01") & Q(alojamento__cama=6))
    q01c7 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="01") & Q(alojamento__cama=7))
    q01c8 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="01") & Q(alojamento__cama=8))
    q02c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="02") & Q(alojamento__cama=1))
    q02c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="02") & Q(alojamento__cama=2))
    q02c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="02") & Q(alojamento__cama=3))
    q02c4 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="02") & Q(alojamento__cama=4))
    q02c5 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="02") & Q(alojamento__cama=5))
    q02c6 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="02") & Q(alojamento__cama=6))
    q02c7 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="02") & Q(alojamento__cama=7))
    q02c8 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="02") & Q(alojamento__cama=8))
    q03c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="03") & Q(alojamento__cama=1))
    q03c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="03") & Q(alojamento__cama=2))
    q03c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="03") & Q(alojamento__cama=3))
    q03c4 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="03") & Q(alojamento__cama=4))
    q03c5 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="03") & Q(alojamento__cama=5))
    q03c6 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="03") & Q(alojamento__cama=6))
    q03c7 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="03") & Q(alojamento__cama=7))
    q03c8 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="03") & Q(alojamento__cama=8))
    q04c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="04") & Q(alojamento__cama=1))
    q04c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="04") & Q(alojamento__cama=2))
    q04c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="04") & Q(alojamento__cama=3))
    q04c4 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="04") & Q(alojamento__cama=4))
    q04c5 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="04") & Q(alojamento__cama=5))
    q04c6 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="04") & Q(alojamento__cama=6))
    q04c7 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="04") & Q(alojamento__cama=7))
    q04c8 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="04") & Q(alojamento__cama=8))
    q05c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="05") & Q(alojamento__cama=1))
    q05c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="05") & Q(alojamento__cama=2))
    q05c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="05") & Q(alojamento__cama=3))
    q05c4 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="05") & Q(alojamento__cama=4))
    q05c5 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="05") & Q(alojamento__cama=5))
    q05c6 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="05") & Q(alojamento__cama=6))
    q05c7 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="05") & Q(alojamento__cama=7))
    q05c8 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="05") & Q(alojamento__cama=8))
    q06c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="06") & Q(alojamento__cama=1))
    q06c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="06") & Q(alojamento__cama=2))
    q06c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="06") & Q(alojamento__cama=3))
    q06c4 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="06") & Q(alojamento__cama=4))
    q06c5 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="06") & Q(alojamento__cama=5))
    q06c6 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="06") & Q(alojamento__cama=6))
    q06c7 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="06") & Q(alojamento__cama=7))
    q06c8 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="06") & Q(alojamento__cama=8))
    q07c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="07") & Q(alojamento__cama=1))
    q07c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="07") & Q(alojamento__cama=2))
    q07c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="07") & Q(alojamento__cama=3))
    q07c4 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="07") & Q(alojamento__cama=4))
    q07c5 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="07") & Q(alojamento__cama=5))
    q07c6 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="07") & Q(alojamento__cama=6))
    q07c7 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="07") & Q(alojamento__cama=7))
    q07c8 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="07") & Q(alojamento__cama=8))
    q08c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="08") & Q(alojamento__cama=1))
    q08c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="08") & Q(alojamento__cama=2))
    q08c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="08") & Q(alojamento__cama=3))
    q08c4 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="08") & Q(alojamento__cama=4))
    q08c5 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="08") & Q(alojamento__cama=5))
    q08c6 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="08") & Q(alojamento__cama=6))
    q08c7 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="08") & Q(alojamento__cama=7))
    q08c8 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="08") & Q(alojamento__cama=8))
    q09c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=1))
    q09c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=2))
    q09c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=3))
    q09c4 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=4))
    q09c5 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=5))
    q09c6 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=6))
    q09c7 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=7))
    q09c8 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=8))
    q09c9 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=9))
    q09c10 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=10))
    q09c11 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=11))
    q09c12 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=12))
    q10c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=10) & Q(alojamento__cama=1))
    q10c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=10) & Q(alojamento__cama=2))
    q10c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=10) & Q(alojamento__cama=3))
    q10c4 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=10) & Q(alojamento__cama=4))
    q10c5 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=10) & Q(alojamento__cama=5))
    q10c6 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=10) & Q(alojamento__cama=6))
    q10c7 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=10) & Q(alojamento__cama=7))
    q10c8 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=10) & Q(alojamento__cama=8))
    q10c9 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=10) & Q(alojamento__cama=9))
    q10c10 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="CNR8") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=10) & Q(alojamento__cama=10))

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Alojamento editado com sucesso!')
        return HttpResponseRedirect(reverse("unidade_gestao_alojamentos_casernas_n8_ocupacao"))

    context = {
        'rc': rc,
        'form': form,
        'pessoa': pessoa,
        "q01c1": q01c1,
        "q01c2": q01c2,
        "q01c3": q01c3,
        "q01c4": q01c4,
        "q01c5": q01c5,
        "q01c6": q01c6,
        "q01c7": q01c7,
        "q01c8": q01c8,
        "q02c1": q02c1,
        "q02c2": q02c2,
        "q02c3": q02c3,
        "q02c4": q02c4,
        "q02c5": q02c5,
        "q02c6": q02c6,
        "q02c7": q02c7,
        "q02c8": q02c8,
        "q03c1": q03c1,
        "q03c2": q03c2,
        "q03c3": q03c3,
        "q03c4": q03c4,
        "q03c5": q03c5,
        "q03c6": q03c6,
        "q03c7": q03c7,
        "q03c8": q03c8,
        "q04c1": q04c1,
        "q04c2": q04c2,
        "q04c3": q04c3,
        "q04c4": q04c4,
        "q04c5": q04c5,
        "q04c6": q04c6,
        "q04c7": q04c7,
        "q04c8": q04c8,
        "q05c1": q05c1,
        "q05c2": q05c2,
        "q05c3": q05c3,
        "q05c4": q05c4,
        "q05c5": q05c5,
        "q05c6": q05c6,
        "q05c7": q05c7,
        "q05c8": q05c8,
        "q06c1": q06c1,
        "q06c2": q06c2,
        "q06c3": q06c3,
        "q06c4": q06c4,
        "q06c5": q06c5,
        "q06c6": q06c6,
        "q06c7": q06c7,
        "q06c8": q06c8,
        "q07c1": q07c1,
        "q07c2": q07c2,
        "q07c3": q07c3,
        "q07c4": q07c4,
        "q07c5": q07c5,
        "q07c6": q07c6,
        "q07c7": q07c7,
        "q07c8": q07c8,
        "q08c1": q08c1,
        "q08c2": q08c2,
        "q08c3": q08c3,
        "q08c4": q08c4,
        "q08c5": q08c5,
        "q08c6": q08c6,
        "q09c7": q09c7,
        "q09c8": q09c8,
        "q09c9": q09c9,
        "q09c10": q09c10,
        "q09c11": q09c11,
        "q09c12": q09c12,
        "q08c7": q08c7,
        "q08c8": q08c8,
        "q09c1": q09c1,
        "q09c2": q09c2,
        "q09c3": q09c3,
        "q09c4": q09c4,
        "q09c5": q09c5,
        "q09c6": q09c6,
        "q10c1": q10c1,
        "q10c2": q10c2,
        "q10c3": q10c3,
        "q10c4": q10c4,
        "q10c5": q10c5,
        "q10c6": q10c6,
        "q10c7": q10c7,
        "q10c8": q10c8,
        "q10c9": q10c9,
        "q10c10": q10c10,
    }

    return render(request, 'unidade/gestao_alojamento/casernas/n8/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_oficiais_escrita, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_casernas_n8_ocupacao_apagar(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    alojamento_apagar = get_object_or_404(AtribuicaoAlojamento, user_id=pk, id=pkk).delete()

    context = {
        'pessoa': pessoa,
        'alojamento_apagar': alojamento_apagar,
    }
    return HttpResponseRedirect(reverse("unidade_gestao_alojamentos_casernas_n8_ocupacao"))


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_oficiais_escrita, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_casernas_n8_apagar(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    alojamento_apagar = get_object_or_404(AtribuicaoAlojamento, user_id=pk, id=pkk).delete()

    context = {
        'pessoa': pessoa,
        'alojamento_apagar': alojamento_apagar,
    }
    return HttpResponseRedirect(reverse("unidade_gestao_alojamentos_casernas_n8"))
