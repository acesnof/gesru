"""PAF da secretaria (CompGE): usa a implementação comum em views_gestao_paf_secretarias."""
from django.contrib.auth.decorators import login_required, user_passes_test

from modulos.gestao.v_views import views_gestao_paf_secretarias as paf
from modulos.permissoes import admin_compge_secretaria


@login_required(login_url="/login/")
@user_passes_test(admin_compge_secretaria, login_url='/acesso_negado/')
def compge_secretaria_gestao_paf(request):
    return paf.lista(request, 'compge')


@login_required(login_url="/login/")
@user_passes_test(admin_compge_secretaria, login_url='/acesso_negado/')
def compge_secretaria_gestao_paf_individual_adicionar(request, pk=None):
    return paf.adicionar(request, 'compge', pk)


@login_required(login_url="/login/")
@user_passes_test(admin_compge_secretaria, login_url='/acesso_negado/')
def compge_secretaria_gestao_paf_individual_editar(request, pk=None, pkk=None):
    return paf.editar(request, 'compge', pk, pkk)
