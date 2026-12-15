"""Secretarias das subunidades — Guias de Marcha (novo sistema) do pessoal da subunidade e respetivos pedidos de VP.

Uma só implementação para todas as subunidades; as rotas de cada uma são geradas por `padroes_url(chave)`."""
from modulos.pessoas.vinculadas.models import PessoaVinculada
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from django.urls import path, reverse
from django.utils import timezone

from modulos import permissoes
from modulos.gestao import guias_de_marcha_vp as vp_vistas
from modulos.gestao.templates_secretarias import render_secretaria
from modulos.pessoas.vinculadas.models import GuiaDeMarcha, GuiaDeMarchaPessoa

# chave -> (prefixo do URL, abreviatura da subunidade, permissão, área da secretaria)
SUBUNIDADES = {
    'ccs': ('ccs/secretaria', 'CCS', permissoes.admin_ccs_secretaria, 'ccs'),
    'compge': ('compge/secretaria', 'CompGE', permissoes.admin_compge_secretaria, 'compge'),
    'btm_ccs': ('btm/ccs/secretaria', 'BTm/CCS', permissoes.admin_btm_ccs_secretaria, 'btm_ccs'),
    'btm_ctm': ('btm/ctm/secretaria', 'BTm/CTm', permissoes.admin_btm_ctm_secretaria, 'btm_ctm'),
    'btm_ctmap': ('btm/ctmap/secretaria', 'BTm/CTmAp', permissoes.admin_btm_ctmap_secretaria, 'btm_ctmap'),
}


def _nome(chave, sufixo=''):
    return '{}_secretaria_gestao_guias_de_marcha{}'.format(chave, sufixo)


def guias_da_subunidade(abreviatura):
    """Guias da subunidade: as do pessoal da subunidade em nome de quem a guia está (o titular)."""
    return GuiaDeMarcha.objects.filter(titular__user__pessoa_vinculada_colocacao__subunidade__abreviatura=abreviatura)


def _ctx_vp(chave, guia):
    kw = {'pk': guia.pk}
    return {
        'base': 'secretaria',
        'area': SUBUNIDADES[chave][3],
        'sempre_editavel': True,
        'urls': {
            'voltar': reverse(_nome(chave)) + '?ano={}'.format(guia.ano),
            'form': reverse(_nome(chave, '_vp'), kwargs=kw),
            'apagar': reverse(_nome(chave, '_vp_apagar'), kwargs=kw),
            'imprimir': reverse(_nome(chave, '_vp_imprimir'), kwargs=kw),
            'autorizacao': reverse(_nome(chave, '_vp_autorizacao'), kwargs=kw),
        },
    }


def _vistas(chave):
    _prefixo, abreviatura, permissao, area = SUBUNIDADES[chave]

    def protegida(view):
        return login_required(login_url='/login/')(user_passes_test(permissao, login_url='/acesso_negado/')(view))

    def guia(pk):
        return get_object_or_404(guias_da_subunidade(abreviatura).select_related('destino__distancia_vap', 'titular__user'), pk=pk)

    @protegida
    def lista(request):
        ano_atual = timezone.localdate().year
        anos = sorted(set(GuiaDeMarcha.objects.values_list('ano', flat=True)) | {ano_atual}, reverse=True)
        try:
            ano = int(request.GET.get('ano') or ano_atual)
        except ValueError:
            ano = ano_atual
        guias = (
            guias_da_subunidade(abreviatura).filter(ano=ano)
            .select_related('destino', 'titular', 'pedido_vp', 'titular__user__pessoa_vinculada_identificacao__posto_categoria_civil', 'titular__user__pessoa_vinculada_identificacao__forma_prestacao_servico', 'titular__user__pessoa_vinculada_identificacao__situacao_geral', 'titular__user__pessoa_vinculada_carreira_qualificacao__arma_servico')
            .annotate(total_adicionais=Count('pessoas', filter=Q(pessoas__tipo=GuiaDeMarchaPessoa.TIPO_ADICIONAL), distinct=True))
            .order_by('-numero')
        )
        return render_secretaria(request, 'gestao/comum/gestao_efetivos/guias_de_marcha/lista.html', {
            'guias': guias, 'anos': anos, 'ano': ano, 'chave': chave,
            'rota_imprimir': _nome(chave, '_imprimir'), 'rota_vp': _nome(chave, '_vp'),
            'rota_vp_imprimir': _nome(chave, '_vp_imprimir'), 'rota_antigas': '{}_secretaria_gestao_guia_marcha'.format(chave),
            # o pedido faz-se na Área Individual: o botão é o mesmo
            'pode_pedir': PessoaVinculada.objects.filter(user=request.user).exists(),
        }, area=area)

    @protegida
    def imprimir(request, pk):
        from django.shortcuts import render
        return render(request, 'gestao/guias_de_marcha/imprimir.html', {
            'guia': guia(pk), 'voltar_url': reverse(_nome(chave)),
        })

    @protegida
    def vp(request, pk):
        g = guia(pk)
        return vp_vistas.vp_formulario(request, g, _ctx_vp(chave, g))

    @protegida
    def vp_apagar(request, pk):
        g = guia(pk)
        return vp_vistas.vp_apagar(request, g, _ctx_vp(chave, g))

    @protegida
    def vp_imprimir(request, pk):
        g = guia(pk)
        return vp_vistas.vp_imprimir(request, g, _ctx_vp(chave, g))

    @protegida
    def vp_autorizacao(request, pk):
        g = guia(pk)
        return vp_vistas.vp_autorizacao(request, g, _ctx_vp(chave, g))

    return lista, imprimir, vp, vp_apagar, vp_imprimir, vp_autorizacao


def padroes_url(chave):
    prefixo = SUBUNIDADES[chave][0] + '/gestao/guias_de_marcha/'
    lista, imprimir, vp, vp_apagar, vp_imprimir, vp_autorizacao = _vistas(chave)
    return [
        path(prefixo, lista, name=_nome(chave)),
        path(prefixo + '<int:pk>/imprimir/', imprimir, name=_nome(chave, '_imprimir')),
        path(prefixo + '<int:pk>/vp/', vp, name=_nome(chave, '_vp')),
        path(prefixo + '<int:pk>/vp/apagar/', vp_apagar, name=_nome(chave, '_vp_apagar')),
        path(prefixo + '<int:pk>/vp/imprimir/', vp_imprimir, name=_nome(chave, '_vp_imprimir')),
        path(prefixo + '<int:pk>/vp/autorizacao/', vp_autorizacao, name=_nome(chave, '_vp_autorizacao')),
    ]
