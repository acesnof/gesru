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
def unidade_gestao_alojamentos_messes_oficiais(request):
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
        Q(alojamento__local="MOFI")).order_by('alojamento__andar', 'alojamento__quarto')

    pessoas_vinculadas_filter = AtribuicaoAlojamentoFilter(request.GET, queryset=alojamentos)

    context = {
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
    }
    return render(request, 'unidade/gestao_alojamento/messes/oficiais/messe.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_oficiais_leitura, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_messes_oficiais_imprimir(request):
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
        Q(alojamento__local="MOFI")).order_by('alojamento__andar', 'alojamento__quarto')

    pessoas_vinculadas_filter = AtribuicaoAlojamentoFilter(request.GET, queryset=alojamentos)

    context = {
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
    }
    return render(request, 'unidade/gestao_alojamento/messes/oficiais/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_oficiais_leitura, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_messes_oficiais_global(request):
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
        Q(alojamento__local="MOFI")).order_by('alojamento__andar', 'alojamento__quarto')

    pessoas_vinculadas_filter = AtribuicaoAlojamentoFilter(request.GET, queryset=alojamentos)

    context = {
        "e_global": e_global,
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
    }
    return render(request, 'unidade/gestao_alojamento/messes/oficiais/messe.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_oficiais_leitura, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_messes_oficiais_rc(request):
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
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).order_by('alojamento__quarto', 'alojamento__cama')

    q01c1 = atribuicao.filter(Q(alojamento__quarto="01") & Q(alojamento__cama=1))
    q01c2 = atribuicao.filter(Q(alojamento__quarto="01") & Q(alojamento__cama=2))
    q02c1 = atribuicao.filter(Q(alojamento__quarto="02") & Q(alojamento__cama=1))
    q02c2 = atribuicao.filter(Q(alojamento__quarto="02") & Q(alojamento__cama=2))
    q03c1 = atribuicao.filter(Q(alojamento__quarto="03") & Q(alojamento__cama=1))
    q03c2 = atribuicao.filter(Q(alojamento__quarto="03") & Q(alojamento__cama=2))
    q04c1 = atribuicao.filter(Q(alojamento__quarto="04") & Q(alojamento__cama=1))
    q04c2 = atribuicao.filter(Q(alojamento__quarto="04") & Q(alojamento__cama=2))
    q05c1 = atribuicao.filter(Q(alojamento__quarto="05") & Q(alojamento__cama=1))
    q05c2 = atribuicao.filter(Q(alojamento__quarto="05") & Q(alojamento__cama=2))
    q06c1 = atribuicao.filter(Q(alojamento__quarto="06") & Q(alojamento__cama=1))
    q06c2 = atribuicao.filter(Q(alojamento__quarto="06") & Q(alojamento__cama=2))
    q08c1 = atribuicao.filter(Q(alojamento__quarto="08") & Q(alojamento__cama=1))
    q08c2 = atribuicao.filter(Q(alojamento__quarto="08") & Q(alojamento__cama=2))
    q09c1 = atribuicao.filter(Q(alojamento__quarto="09") & Q(alojamento__cama=1))
    q09c2 = atribuicao.filter(Q(alojamento__quarto="09") & Q(alojamento__cama=2))
    q10c1 = atribuicao.filter(Q(alojamento__quarto=10) & Q(alojamento__cama=1))
    q10c2 = atribuicao.filter(Q(alojamento__quarto=10) & Q(alojamento__cama=2))
    q11c1 = atribuicao.filter(Q(alojamento__quarto=11) & Q(alojamento__cama=1))
    q11c2 = atribuicao.filter(Q(alojamento__quarto=11) & Q(alojamento__cama=2))
    q12c1 = atribuicao.filter(Q(alojamento__quarto=12) & Q(alojamento__cama=1))
    q12c2 = atribuicao.filter(Q(alojamento__quarto=12) & Q(alojamento__cama=2))
    q12c3 = atribuicao.filter(Q(alojamento__quarto=12) & Q(alojamento__cama=3))
    q13c1 = atribuicao.filter(Q(alojamento__quarto=13) & Q(alojamento__cama=1))
    q13c2 = atribuicao.filter(Q(alojamento__quarto=13) & Q(alojamento__cama=2))
    q13c3 = atribuicao.filter(Q(alojamento__quarto=13) & Q(alojamento__cama=3))
    q14c1 = atribuicao.filter(Q(alojamento__quarto=14) & Q(alojamento__cama=1))
    q14c2 = atribuicao.filter(Q(alojamento__quarto=14) & Q(alojamento__cama=2))
    q14c3 = atribuicao.filter(Q(alojamento__quarto=14) & Q(alojamento__cama=3))
    q15c1 = atribuicao.filter(Q(alojamento__quarto=15) & Q(alojamento__cama=1))
    q15c2 = atribuicao.filter(Q(alojamento__quarto=15) & Q(alojamento__cama=2))
    q15c3 = atribuicao.filter(Q(alojamento__quarto=15) & Q(alojamento__cama=3))

    context = {
        "atribuicao": atribuicao,
        "pessoas_vinculadas": pessoas_vinculadas,
        "q01c1": q01c1,
        "q01c2": q01c2,
        "q02c1": q02c1,
        "q02c2": q02c2,
        "q03c1": q03c1,
        "q03c2": q03c2,
        "q04c1": q04c1,
        "q04c2": q04c2,
        "q05c1": q05c1,
        "q05c2": q05c2,
        "q06c1": q06c1,
        "q06c2": q06c2,
        "q08c1": q08c1,
        "q08c2": q08c2,
        "q09c1": q09c1,
        "q09c2": q09c2,
        "q10c1": q10c1,
        "q10c2": q10c2,
        "q11c1": q11c1,
        "q11c2": q11c2,
        "q12c1": q12c1,
        "q12c2": q12c2,
        "q12c3": q12c3,
        "q13c1": q13c1,
        "q13c2": q13c2,
        "q13c3": q13c3,
        "q14c1": q14c1,
        "q14c2": q14c2,
        "q14c3": q14c3,
        "q15c1": q15c1,
        "q15c2": q15c2,
        "q15c3": q15c3,
    }

    return render(request, 'unidade/gestao_alojamento/messes/oficiais/res_chao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_oficiais_leitura, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_messes_oficiais_1a(request):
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
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).order_by('alojamento__quarto', 'alojamento__cama')

    q18c1 = atribuicao.filter(Q(alojamento__quarto=18) & Q(alojamento__cama=1))
    q18c2 = atribuicao.filter(Q(alojamento__quarto=18) & Q(alojamento__cama=2))
    q19c1 = atribuicao.filter(Q(alojamento__quarto=19) & Q(alojamento__cama=1))
    q19c2 = atribuicao.filter(Q(alojamento__quarto=19) & Q(alojamento__cama=2))
    q20c1 = atribuicao.filter(Q(alojamento__quarto=20) & Q(alojamento__cama=1))
    q20c2 = atribuicao.filter(Q(alojamento__quarto=20) & Q(alojamento__cama=2))
    q21c1 = atribuicao.filter(Q(alojamento__quarto=21) & Q(alojamento__cama=1))
    q21c2 = atribuicao.filter(Q(alojamento__quarto=21) & Q(alojamento__cama=2))
    q22c1 = atribuicao.filter(Q(alojamento__quarto=22) & Q(alojamento__cama=1))
    q22c2 = atribuicao.filter(Q(alojamento__quarto=22) & Q(alojamento__cama=2))
    q23c1 = atribuicao.filter(Q(alojamento__quarto=23) & Q(alojamento__cama=1))
    q23c2 = atribuicao.filter(Q(alojamento__quarto=23) & Q(alojamento__cama=2))
    q24c1 = atribuicao.filter(Q(alojamento__quarto=24) & Q(alojamento__cama=1))
    q24c2 = atribuicao.filter(Q(alojamento__quarto=24) & Q(alojamento__cama=2))
    q25c1 = atribuicao.filter(Q(alojamento__quarto=25) & Q(alojamento__cama=1))
    q25c2 = atribuicao.filter(Q(alojamento__quarto=25) & Q(alojamento__cama=2))
    q26c1 = atribuicao.filter(Q(alojamento__quarto=26) & Q(alojamento__cama=1))
    q26c2 = atribuicao.filter(Q(alojamento__quarto=26) & Q(alojamento__cama=2))
    q27c1 = atribuicao.filter(Q(alojamento__quarto=27) & Q(alojamento__cama=1))
    q27c2 = atribuicao.filter(Q(alojamento__quarto=27) & Q(alojamento__cama=2))
    q27c3 = atribuicao.filter(Q(alojamento__quarto=27) & Q(alojamento__cama=3))
    q28c1 = atribuicao.filter(Q(alojamento__quarto=28) & Q(alojamento__cama=1))
    q28c2 = atribuicao.filter(Q(alojamento__quarto=28) & Q(alojamento__cama=2))
    q28c3 = atribuicao.filter(Q(alojamento__quarto=28) & Q(alojamento__cama=3))
    q29c1 = atribuicao.filter(Q(alojamento__quarto=29) & Q(alojamento__cama=1))
    q29c2 = atribuicao.filter(Q(alojamento__quarto=29) & Q(alojamento__cama=2))
    q29c3 = atribuicao.filter(Q(alojamento__quarto=29) & Q(alojamento__cama=3))
    q30c1 = atribuicao.filter(Q(alojamento__quarto=30) & Q(alojamento__cama=1))
    q30c2 = atribuicao.filter(Q(alojamento__quarto=30) & Q(alojamento__cama=2))
    q30c3 = atribuicao.filter(Q(alojamento__quarto=30) & Q(alojamento__cama=3))
    q31c1 = atribuicao.filter(Q(alojamento__quarto=31) & Q(alojamento__cama=1))
    q31c2 = atribuicao.filter(Q(alojamento__quarto=31) & Q(alojamento__cama=2))
    q31c3 = atribuicao.filter(Q(alojamento__quarto=31) & Q(alojamento__cama=3))

    context = {
        "atribuicao": atribuicao,
        "pessoas_vinculadas": pessoas_vinculadas,
        "q18c1": q18c1,
        "q18c2": q18c2,
        "q19c1": q19c1,
        "q19c2": q19c2,
        "q20c1": q20c1,
        "q20c2": q20c2,
        "q21c1": q21c1,
        "q21c2": q21c2,
        "q22c1": q22c1,
        "q22c2": q22c2,
        "q23c1": q23c1,
        "q23c2": q23c2,
        "q24c1": q24c1,
        "q24c2": q24c2,
        "q25c1": q25c1,
        "q25c2": q25c2,
        "q26c1": q26c1,
        "q26c2": q26c2,
        "q27c1": q27c1,
        "q27c2": q27c2,
        "q27c3": q27c3,
        "q28c1": q28c1,
        "q28c2": q28c2,
        "q28c3": q28c3,
        "q29c1": q29c1,
        "q29c2": q29c2,
        "q29c3": q29c3,
        "q30c1": q30c1,
        "q30c2": q30c2,
        "q30c3": q30c3,
        "q31c1": q31c1,
        "q31c2": q31c2,
        "q31c3": q31c3,
    }
    return render(request, 'unidade/gestao_alojamento/messes/oficiais/primeiro_piso.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_oficiais_escrita, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_messes_oficiais_rc_adicionar(request, pk=None):
    rc = 1
    hoje = timezone.now().date()
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    form = AtribuicaoAlojamentoMOFIRCForm(request.POST or None, request.FILES or None, initial={'user': pk})

    q01c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="01") & Q(alojamento__cama=1))
    q01c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="01") & Q(alojamento__cama=2))
    q02c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="02") & Q(alojamento__cama=1))
    q02c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="02") & Q(alojamento__cama=2))
    q03c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="03") & Q(alojamento__cama=1))
    q03c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="03") & Q(alojamento__cama=2))
    q04c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="04") & Q(alojamento__cama=1))
    q04c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="04") & Q(alojamento__cama=2))
    q05c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="05") & Q(alojamento__cama=1))
    q05c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="05") & Q(alojamento__cama=2))
    q06c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="06") & Q(alojamento__cama=1))
    q06c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="06") & Q(alojamento__cama=2))
    q08c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="08") & Q(alojamento__cama=1))
    q08c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="08") & Q(alojamento__cama=2))
    q09c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=1))
    q09c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=2))
    q10c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=10) & Q(alojamento__cama=1))
    q10c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=10) & Q(alojamento__cama=2))
    q11c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=11) & Q(alojamento__cama=1))
    q11c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=11) & Q(alojamento__cama=2))
    q12c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=12) & Q(alojamento__cama=1))
    q12c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=12) & Q(alojamento__cama=2))
    q12c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=12) & Q(alojamento__cama=3))
    q13c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=13) & Q(alojamento__cama=1))
    q13c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=13) & Q(alojamento__cama=2))
    q13c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=13) & Q(alojamento__cama=3))
    q14c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=14) & Q(alojamento__cama=1))
    q14c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=14) & Q(alojamento__cama=2))
    q14c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=14) & Q(alojamento__cama=3))
    q15c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=15) & Q(alojamento__cama=1))
    q15c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=15) & Q(alojamento__cama=2))
    q15c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=15) & Q(alojamento__cama=3))

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Alojamento adicionado com sucesso!')
        return HttpResponseRedirect(reverse("unidade_gestao_alojamentos_messes_oficiais_rc"))

    context = {
        'rc': rc,
        'form': form,
        'pessoa': pessoa,
        "q01c1": q01c1,
        "q01c2": q01c2,
        "q02c1": q02c1,
        "q02c2": q02c2,
        "q03c1": q03c1,
        "q03c2": q03c2,
        "q04c1": q04c1,
        "q04c2": q04c2,
        "q05c1": q05c1,
        "q05c2": q05c2,
        "q06c1": q06c1,
        "q06c2": q06c2,
        "q08c1": q08c1,
        "q08c2": q08c2,
        "q09c1": q09c1,
        "q09c2": q09c2,
        "q10c1": q10c1,
        "q10c2": q10c2,
        "q11c1": q11c1,
        "q11c2": q11c2,
        "q12c1": q12c1,
        "q12c2": q12c2,
        "q12c3": q12c3,
        "q13c1": q13c1,
        "q13c2": q13c2,
        "q13c3": q13c3,
        "q14c1": q14c1,
        "q14c2": q14c2,
        "q14c3": q14c3,
        "q15c1": q15c1,
        "q15c2": q15c2,
        "q15c3": q15c3,
    }
    return render(request, 'unidade/gestao_alojamento/messes/oficiais/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_oficiais_escrita, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_messes_oficiais_rc_editar(request, pk=None, pkk=None):
    rc = 1
    hoje = timezone.now().date()
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    alojamento = get_object_or_404(AtribuicaoAlojamento, id=pkk)
    form = AtribuicaoAlojamentoMOFIRCForm(request.POST or None, request.FILES or None, instance=alojamento)

    q01c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="01") & Q(alojamento__cama=1))
    q01c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="01") & Q(alojamento__cama=2))
    q02c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="02") & Q(alojamento__cama=1))
    q02c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="02") & Q(alojamento__cama=2))
    q03c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="03") & Q(alojamento__cama=1))
    q03c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="03") & Q(alojamento__cama=2))
    q04c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="04") & Q(alojamento__cama=1))
    q04c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="04") & Q(alojamento__cama=2))
    q05c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="05") & Q(alojamento__cama=1))
    q05c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="05") & Q(alojamento__cama=2))
    q06c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="06") & Q(alojamento__cama=1))
    q06c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="06") & Q(alojamento__cama=2))
    q08c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="08") & Q(alojamento__cama=1))
    q08c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="08") & Q(alojamento__cama=2))
    q09c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=1))
    q09c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto="09") & Q(alojamento__cama=2))
    q10c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=10) & Q(alojamento__cama=1))
    q10c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=10) & Q(alojamento__cama=2))
    q11c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=11) & Q(alojamento__cama=1))
    q11c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=11) & Q(alojamento__cama=2))
    q12c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=12) & Q(alojamento__cama=1))
    q12c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=12) & Q(alojamento__cama=2))
    q12c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=12) & Q(alojamento__cama=3))
    q13c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=13) & Q(alojamento__cama=1))
    q13c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=13) & Q(alojamento__cama=2))
    q13c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=13) & Q(alojamento__cama=3))
    q14c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=14) & Q(alojamento__cama=1))
    q14c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=14) & Q(alojamento__cama=2))
    q14c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=14) & Q(alojamento__cama=3))
    q15c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=15) & Q(alojamento__cama=1))
    q15c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=15) & Q(alojamento__cama=2))
    q15c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="RC") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=15) & Q(alojamento__cama=3))

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Alojamento editado com sucesso!')
        return HttpResponseRedirect(reverse("unidade_gestao_alojamentos_messes_oficiais_rc"))

    context = {
        'rc': rc,
        'form': form,
        'pessoa': pessoa,
        "q01c1": q01c1,
        "q01c2": q01c2,
        "q02c1": q02c1,
        "q02c2": q02c2,
        "q03c1": q03c1,
        "q03c2": q03c2,
        "q04c1": q04c1,
        "q04c2": q04c2,
        "q05c1": q05c1,
        "q05c2": q05c2,
        "q06c1": q06c1,
        "q06c2": q06c2,
        "q08c1": q08c1,
        "q08c2": q08c2,
        "q09c1": q09c1,
        "q09c2": q09c2,
        "q10c1": q10c1,
        "q10c2": q10c2,
        "q11c1": q11c1,
        "q11c2": q11c2,
        "q12c1": q12c1,
        "q12c2": q12c2,
        "q12c3": q12c3,
        "q13c1": q13c1,
        "q13c2": q13c2,
        "q13c3": q13c3,
        "q14c1": q14c1,
        "q14c2": q14c2,
        "q14c3": q14c3,
        "q15c1": q15c1,
        "q15c2": q15c2,
        "q15c3": q15c3,
    }

    return render(request, 'unidade/gestao_alojamento/messes/oficiais/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_oficiais_escrita, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_messes_oficiais_rc_apagar(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    alojamento_apagar = get_object_or_404(AtribuicaoAlojamento, user_id=pk, id=pkk).delete()

    context = {
        'pessoa': pessoa,
        'alojamento_apagar': alojamento_apagar,
    }
    return HttpResponseRedirect(reverse("unidade_gestao_alojamentos_messes_oficiais_rc"))


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_oficiais_escrita, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_messes_oficiais_1a_adicionar(request, pk=None):
    rc = 0
    hoje = timezone.now().date()
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    form = AtribuicaoAlojamentoMOFI1AForm(request.POST or None, request.FILES or None, initial={'user': pk})

    q18c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=18) & Q(alojamento__cama=1))
    q18c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=18) & Q(alojamento__cama=2))
    q19c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=19) & Q(alojamento__cama=1))
    q19c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=19) & Q(alojamento__cama=2))
    q20c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=20) & Q(alojamento__cama=1))
    q20c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=20) & Q(alojamento__cama=2))
    q21c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=21) & Q(alojamento__cama=1))
    q21c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=21) & Q(alojamento__cama=2))
    q22c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=22) & Q(alojamento__cama=1))
    q22c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=22) & Q(alojamento__cama=2))
    q23c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=23) & Q(alojamento__cama=1))
    q23c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=23) & Q(alojamento__cama=2))
    q24c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=24) & Q(alojamento__cama=1))
    q24c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=24) & Q(alojamento__cama=2))
    q25c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=25) & Q(alojamento__cama=1))
    q25c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=25) & Q(alojamento__cama=2))
    q26c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=26) & Q(alojamento__cama=1))
    q26c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=26) & Q(alojamento__cama=2))
    q27c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=27) & Q(alojamento__cama=1))
    q27c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=27) & Q(alojamento__cama=2))
    q27c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=27) & Q(alojamento__cama=3))
    q28c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=28) & Q(alojamento__cama=1))
    q28c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=28) & Q(alojamento__cama=2))
    q28c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=28) & Q(alojamento__cama=3))
    q29c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=29) & Q(alojamento__cama=1))
    q29c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=29) & Q(alojamento__cama=2))
    q29c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=29) & Q(alojamento__cama=3))
    q30c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=30) & Q(alojamento__cama=1))
    q30c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=30) & Q(alojamento__cama=2))
    q30c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=30) & Q(alojamento__cama=3))
    q31c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=31) & Q(alojamento__cama=1))
    q31c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=31) & Q(alojamento__cama=2))
    q31c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=31) & Q(alojamento__cama=3))

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Alojamento adicionado com sucesso!')
        return HttpResponseRedirect(reverse("unidade_gestao_alojamentos_messes_oficiais_1a"))

    context = {
        'rc': rc,
        'form': form,
        'pessoa': pessoa,
        "q18c1": q18c1,
        "q18c2": q18c2,
        "q19c1": q19c1,
        "q19c2": q19c2,
        "q20c1": q20c1,
        "q20c2": q20c2,
        "q21c1": q21c1,
        "q21c2": q21c2,
        "q22c1": q22c1,
        "q22c2": q22c2,
        "q23c1": q23c1,
        "q23c2": q23c2,
        "q24c1": q24c1,
        "q24c2": q24c2,
        "q25c1": q25c1,
        "q25c2": q25c2,
        "q26c1": q26c1,
        "q26c2": q26c2,
        "q27c1": q27c1,
        "q27c2": q27c2,
        "q27c3": q27c3,
        "q28c1": q28c1,
        "q28c2": q28c2,
        "q28c3": q28c3,
        "q29c1": q29c1,
        "q29c2": q29c2,
        "q29c3": q29c3,
        "q30c1": q30c1,
        "q30c2": q30c2,
        "q30c3": q30c3,
        "q31c1": q31c1,
        "q31c2": q31c2,
        "q31c3": q31c3,
    }
    return render(request, 'unidade/gestao_alojamento/messes/oficiais/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_oficiais_escrita, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_messes_oficiais_1a_editar(request, pk=None, pkk=None):
    rc = 0
    hoje = timezone.now().date()
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    alojamento = get_object_or_404(AtribuicaoAlojamento, id=pkk)
    form = AtribuicaoAlojamentoMOFI1AForm(request.POST or None, request.FILES or None, instance=alojamento)

    q18c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=18) & Q(alojamento__cama=1))
    q18c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=18) & Q(alojamento__cama=2))
    q19c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=19) & Q(alojamento__cama=1))
    q19c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=19) & Q(alojamento__cama=2))
    q20c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=20) & Q(alojamento__cama=1))
    q20c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=20) & Q(alojamento__cama=2))
    q21c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=21) & Q(alojamento__cama=1))
    q21c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=21) & Q(alojamento__cama=2))
    q22c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=22) & Q(alojamento__cama=1))
    q22c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=22) & Q(alojamento__cama=2))
    q23c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=23) & Q(alojamento__cama=1))
    q23c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=23) & Q(alojamento__cama=2))
    q24c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=24) & Q(alojamento__cama=1))
    q24c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=24) & Q(alojamento__cama=2))
    q25c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=25) & Q(alojamento__cama=1))
    q25c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=25) & Q(alojamento__cama=2))
    q26c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=26) & Q(alojamento__cama=1))
    q26c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=26) & Q(alojamento__cama=2))
    q27c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=27) & Q(alojamento__cama=1))
    q27c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=27) & Q(alojamento__cama=2))
    q27c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=27) & Q(alojamento__cama=3))
    q28c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=28) & Q(alojamento__cama=1))
    q28c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=28) & Q(alojamento__cama=2))
    q28c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=28) & Q(alojamento__cama=3))
    q29c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=29) & Q(alojamento__cama=1))
    q29c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=29) & Q(alojamento__cama=2))
    q29c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=29) & Q(alojamento__cama=3))
    q30c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=30) & Q(alojamento__cama=1))
    q30c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=30) & Q(alojamento__cama=2))
    q30c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=30) & Q(alojamento__cama=3))
    q31c1 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=31) & Q(alojamento__cama=1))
    q31c2 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=31) & Q(alojamento__cama=2))
    q31c3 = AtribuicaoAlojamento.objects.filter(
        Q(alojamento__local="MOFI") &
        Q(alojamento__andar="1A") &
        Q(data_fim__gte=hoje)).filter(Q(alojamento__quarto=31) & Q(alojamento__cama=3))

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Alojamento editado com sucesso!')
        return HttpResponseRedirect(reverse("unidade_gestao_alojamentos_messes_oficiais_1a"))

    context = {
        'rc': rc,
        'form': form,
        'pessoa': pessoa,
        "q18c1": q18c1,
        "q18c2": q18c2,
        "q19c1": q19c1,
        "q19c2": q19c2,
        "q20c1": q20c1,
        "q20c2": q20c2,
        "q21c1": q21c1,
        "q21c2": q21c2,
        "q22c1": q22c1,
        "q22c2": q22c2,
        "q23c1": q23c1,
        "q23c2": q23c2,
        "q24c1": q24c1,
        "q24c2": q24c2,
        "q25c1": q25c1,
        "q25c2": q25c2,
        "q26c1": q26c1,
        "q26c2": q26c2,
        "q27c1": q27c1,
        "q27c2": q27c2,
        "q27c3": q27c3,
        "q28c1": q28c1,
        "q28c2": q28c2,
        "q28c3": q28c3,
        "q29c1": q29c1,
        "q29c2": q29c2,
        "q29c3": q29c3,
        "q30c1": q30c1,
        "q30c2": q30c2,
        "q30c3": q30c3,
        "q31c1": q31c1,
        "q31c2": q31c2,
        "q31c3": q31c3,
    }
    return render(request, 'unidade/gestao_alojamento/messes/oficiais/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_oficiais_escrita, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_messes_oficiais_apagar(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    alojamento_apagar = get_object_or_404(AtribuicaoAlojamento, user_id=pk, id=pkk).delete()

    context = {
        'pessoa': pessoa,
        'alojamento_apagar': alojamento_apagar,
    }
    return HttpResponseRedirect(reverse("unidade_gestao_alojamentos_messes_oficiais"))


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_alojamento_messe_oficiais_escrita, login_url='/acesso_negado/')
def unidade_gestao_alojamentos_messes_oficiais_1a_apagar(request, pk=None, pkk=None):
    pessoa = get_object_or_404(PessoaVinculada, user=pk)
    alojamento_apagar = get_object_or_404(AtribuicaoAlojamento, user_id=pk, id=pkk).delete()

    context = {
        'pessoa': pessoa,
        'alojamento_apagar': alojamento_apagar,
    }
    return HttpResponseRedirect(reverse("unidade_gestao_alojamentos_messes_oficiais_1a"))
