from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_GET

from modulos.administracao.views.views_ficha_individual import resposta_ficha_individual
from modulos.gestao.decorators import admin_em_secpes_pessoal_sarg_pessoal
from modulos.pessoas.vinculadas.models import PessoaVinculada


@login_required(login_url='/login/')
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
@require_GET
def em_secpes_pessoal_ficha_individual(request, pk):
    pessoa = get_object_or_404(
        PessoaVinculada.objects.select_related('user'), pk=pk, conta_administrativa=False,
    )
    return resposta_ficha_individual(request, pessoa)
