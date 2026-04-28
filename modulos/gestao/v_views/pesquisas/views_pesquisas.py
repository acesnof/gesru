from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.decorators import *


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_total, login_url='/acesso_negado/')
def pesquisas(request):
    return render(request, 'gestao/pesquisas/index.html')


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_alimentacao, login_url='/acesso_negado/')
def pesquisas_alimentacao(request):
    return render(request,
                  'gestao/pesquisas/alimentacao/index.html')


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_previsao_efetivo, login_url='/acesso_negado/')
def pesquisas_previsao_efetivo(request):
    return render(request, 'gestao/pesquisas/previsao_efetivo/index.html')
