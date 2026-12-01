"""PAF da secretaria (SecPes): usa a implementação comum em views_gestao_paf_secretarias."""
from django.contrib.auth.decorators import login_required, user_passes_test

from modulos.gestao.v_views import views_gestao_paf_secretarias as paf
from modulos.permissoes import admin_em_secpes_pessoal, admin_em_secpes_pessoal_sarg_pessoal


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_paf(request):
    return paf.lista(request, 'em_secpes')


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_paf_individual_adicionar(request, pk=None):
    return paf.adicionar(request, 'em_secpes', pk)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_paf_individual_editar(request, pk=None, pkk=None):
    return paf.editar(request, 'em_secpes', pk, pkk)
