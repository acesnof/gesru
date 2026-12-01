from django.contrib.auth.decorators import login_required, user_passes_test

from modulos.gestao.abono_diaria import abono_diaria
from modulos.permissoes import admin_btm_ctmap_adj_cmdt


# Abono de diária (comunicação de serviço) - lógica e template comuns em modulos/gestao/abono_diaria.py
@login_required(login_url="/login/")
@user_passes_test(admin_btm_ctmap_adj_cmdt, login_url='/acesso_negado/')
def btm_ctmap_abono_diaria(request):
    return abono_diaria(request, 'btm_ctmap')
