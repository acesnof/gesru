from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.decorators import *


# Estado Maior

@login_required(login_url="/login/")
@user_passes_test(admin_em, login_url='/acesso_negado/')
def em(request):
    return render(request, 'gestao/em/index.html')