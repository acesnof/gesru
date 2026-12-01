"""PAF da secretaria (BTm/CTm): usa a implementação comum em views_gestao_paf_secretarias."""
from django.contrib.auth.decorators import login_required, user_passes_test

from modulos.gestao.v_views import views_gestao_paf_secretarias as paf
from modulos.permissoes import admin_btm_ctm_secretaria


@login_required(login_url="/login/")
@user_passes_test(admin_btm_ctm_secretaria, login_url='/acesso_negado/')
def btm_ctm_secretaria_gestao_paf(request):
    return paf.lista(request, 'btm_ctm')


@login_required(login_url="/login/")
@user_passes_test(admin_btm_ctm_secretaria, login_url='/acesso_negado/')
def btm_ctm_secretaria_gestao_paf_individual_adicionar(request, pk=None):
    return paf.adicionar(request, 'btm_ctm', pk)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_ctm_secretaria, login_url='/acesso_negado/')
def btm_ctm_secretaria_gestao_paf_individual_editar(request, pk=None, pkk=None):
    return paf.editar(request, 'btm_ctm', pk, pkk)
