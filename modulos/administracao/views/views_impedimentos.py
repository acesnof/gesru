"""Catálogo de Impedimentos/Funções/Cargos: gestão em modal AJAX (só ADMIN Administradores)."""
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.template.loader import render_to_string
from django.views.decorators.http import require_http_methods

from modulos.administracao.forms import ImpedimentoFuncaoCargoForm
from modulos.administracao.models import ImpedimentoFuncaoCargo
from modulos.gestao.impedimentos import TEMPLATE_BASE, e_admin_administradores


def _formulario(request, instancia=None):
    if request.method == 'POST':
        form = ImpedimentoFuncaoCargoForm(request.POST, instance=instancia)
        if form.is_valid():
            form.save()
            return JsonResponse({'success': True, 'message': 'Impedimento/Função/Cargo guardado.'})
    else:
        form = ImpedimentoFuncaoCargoForm(instance=instancia)
    html = render_to_string(f'{TEMPLATE_BASE}/modals/_catalogo_form.html', {
        'form': form, 'objeto': instancia,
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


@login_required(login_url='/login/')
@user_passes_test(e_admin_administradores, login_url='/acesso_negado/')
@require_http_methods(['GET', 'POST'])
def impedimento_funcao_cargo_adicionar(request):
    return _formulario(request)


@login_required(login_url='/login/')
@user_passes_test(e_admin_administradores, login_url='/acesso_negado/')
@require_http_methods(['GET', 'POST'])
def impedimento_funcao_cargo_editar(request, pk):
    return _formulario(request, get_object_or_404(ImpedimentoFuncaoCargo, pk=pk))


@login_required(login_url='/login/')
@user_passes_test(e_admin_administradores, login_url='/acesso_negado/')
@require_http_methods(['GET', 'POST'])
def impedimento_funcao_cargo_apagar(request, pk):
    objeto = get_object_or_404(ImpedimentoFuncaoCargo.objects.select_related('dependencia'), pk=pk)
    atribuicoes = objeto.pessoavinculadaimpedimentofuncaocargo_set.count()
    if request.method == 'POST':
        objeto.delete()
        return JsonResponse({'success': True, 'message': 'Impedimento/Função/Cargo apagado.'})
    html = render_to_string(f'{TEMPLATE_BASE}/modals/_catalogo_apagar.html', {
        'objeto': objeto, 'atribuicoes': atribuicoes,
    }, request=request)
    return JsonResponse({'success': False, 'html': html})
