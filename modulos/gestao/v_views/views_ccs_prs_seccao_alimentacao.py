from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test

from modulos.gestao.decorators import *


@login_required(login_url="/login/")
@user_passes_test(admin_ccs_sec_alim, login_url='/acesso_negado/')
def ccs_prs_secalim(request):
    return render(request,
                  'gestao/ccs/pelotao_reabastecimento_servicos/seccao_alimentacao/index.html')


@login_required(login_url="/login/")
@user_passes_test(admin_ccs_sec_alim, login_url='/acesso_negado/')
def ccs_prs_secalim_alimentacao(request):
    return render(request,
                  'gestao/ccs/pelotao_reabastecimento_servicos/seccao_alimentacao/alimentacao/index.html')
