"""Impressão de Louvores — uma só implementação para a SecPes e para as secretarias das subunidades.

Cada área grava os seus próprios rascunhos (`LouvorImpressao.area`) e só vê esses. As rotas de
cada secretaria são geradas por `padroes_url(chave)`; a SecPes mantém as suas em urls_em_secpes."""
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import path
from django.views.decorators.http import require_http_methods

from modulos import permissoes
from modulos.gestao.forms import LouvorImpressaoForm
from modulos.gestao.models import LouvorImpressao

# chave -> (prefixo do URL, nome apresentado, permissão)
AREAS = {
    'ccs': ('ccs/secretaria', 'CCS', permissoes.admin_ccs_secretaria),
    'compge': ('compge/secretaria', 'CompGE', permissoes.admin_compge_secretaria),
    'btm': ('btm/secretaria', 'BTm', permissoes.admin_btm_secretaria),
    'btm_ccs': ('btm/ccs/secretaria', 'BTm/CCS', permissoes.admin_btm_ccs_secretaria),
    'btm_ctm': ('btm/ctm/secretaria', 'BTm/CTm', permissoes.admin_btm_ctm_secretaria),
    'btm_ctmap': ('btm/ctmap/secretaria', 'BTm/CTmAp', permissoes.admin_btm_ctmap_secretaria),
}


def nome_rota(chave, sufixo=''):
    return '{}_secretaria_impressao_louvores{}'.format(chave, sufixo)


def impressao_louvores(request, area, rota_lista, rota_editar, pk=None, subtitulo=''):
    rascunhos = LouvorImpressao.objects.filter(area=area)
    louvor = get_object_or_404(rascunhos, pk=pk) if pk else LouvorImpressao(criado_por=request.user, area=area)
    pode_apagar = bool(louvor.pk and louvor.criado_por_id == request.user.pk)
    if request.method == 'POST' and request.POST.get('acao') == 'apagar':
        if not pode_apagar:
            raise PermissionDenied
        louvor.delete()
        return redirect(rota_lista)
    form = LouvorImpressaoForm(request.POST if request.method == 'POST' else None, instance=louvor)
    if request.method == 'POST' and form.is_valid():
        louvor = form.save()
        return redirect(rota_editar, pk=louvor.pk)
    return render(request, 'gestao/em/secpes/impressao_louvores.html', {
        'form': form,
        'louvor': louvor,
        'rascunhos': rascunhos,
        'pode_apagar': pode_apagar,
        'rota_lista': rota_lista,
        'rota_editar': rota_editar,
        'subtitulo': subtitulo,
    })


def _vista(chave):
    _prefixo, nome, permissao = AREAS[chave]

    @login_required(login_url='/login/')
    @user_passes_test(permissao, login_url='/acesso_negado/')
    @require_http_methods(['GET', 'POST'])
    def vista(request, pk=None):
        return impressao_louvores(request, chave, nome_rota(chave), nome_rota(chave, '_editar'), pk, subtitulo=nome)

    return vista


def padroes_url(chave):
    prefixo = AREAS[chave][0] + '/impressao_louvores/'
    vista = _vista(chave)
    return [
        path(prefixo, vista, name=nome_rota(chave)),
        path(prefixo + '<int:pk>/', vista, name=nome_rota(chave, '_editar')),
    ]
