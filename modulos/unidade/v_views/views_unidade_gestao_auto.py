"""Gestão Auto (menu Unidade) — os parques auto criados pela Secção Logística.

Quem vê:
  * Secção Logística e administradores: todos os parques;
  * chefe e funcionários de um parque: só esse parque.
A criação dos parques e a atribuição das viaturas fazem-se na Gestão Viaturas da Logística.
"""
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Prefetch, Q
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render

from modulos.pessoas.vinculadas.models import PessoaVinculada
from modulos.unidade.models import Viatura, ViaturaParqueAuto
from modulos.unidade.v_views.views_unidade_gestao_viaturas import PESSOA_RELACOES

TEMPLATES = 'unidade/gestao_auto/'


def _parques(user):
    return (
        ViaturaParqueAuto.visiveis_para(user)
        .annotate(
            n_viaturas=Count('viaturas', distinct=True),
            n_ecosf=Count('viaturas', filter=Q(viaturas__atribuicao=Viatura.ECOSF), distinct=True),
            n_cf=Count('viaturas', filter=Q(viaturas__atribuicao=Viatura.CF), distinct=True),
        )
        .select_related(*('chefe__' + r for r in PESSOA_RELACOES))
        .prefetch_related(Prefetch('pessoal', queryset=PessoaVinculada.objects.select_related(*PESSOA_RELACOES)
                                   .order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')))
        .order_by('nome')
    )


def _funcao(parque, user):
    """Função do utilizador no parque, para o mostrar no cartão («Chefe», «Funcionário»)."""
    if parque.chefe and parque.chefe.user_id == user.pk:
        return 'Chefe'
    if any(p.user_id == user.pk for p in parque.pessoal.all()):
        return 'Funcionário'
    return ''


@login_required(login_url='/login/')
def unidade_gestao_auto(request):
    gestor = ViaturaParqueAuto.gere_todos(request.user)
    parques = list(_parques(request.user))
    if not gestor and not parques:
        return HttpResponseRedirect('/acesso_negado/')
    for parque in parques:
        parque.funcao = _funcao(parque, request.user)
    totais = {
        'parques': len(parques),
        'viaturas': sum(p.n_viaturas for p in parques),
        'ecosf': sum(p.n_ecosf for p in parques),
        'cf': sum(p.n_cf for p in parques),
    }
    if gestor:
        totais['sem_parque'] = Viatura.objects.filter(parque__isnull=True).count()
    return render(request, TEMPLATES + 'dashboard.html', {'parques': parques, 'totais': totais, 'gestor': gestor})


@login_required(login_url='/login/')
def unidade_gestao_auto_parque(request, pk):
    gestor = ViaturaParqueAuto.gere_todos(request.user)
    if not ViaturaParqueAuto.visiveis_para(request.user).filter(pk=pk).exists():
        # existe mas não é dele: acesso negado; não existe: 404
        get_object_or_404(ViaturaParqueAuto, pk=pk)
        return HttpResponseRedirect('/acesso_negado/')
    parque = _parques(request.user).get(pk=pk)
    parque.funcao = _funcao(parque, request.user)
    viaturas = list(
        parque.viaturas.select_related('subcategoria__categoria')
        .order_by('subcategoria__categoria__ordem', 'subcategoria__categoria__nome', 'subcategoria__ordem', 'subcategoria__nome', 'nna', 'matricula')
    )
    por_categoria = {}
    for viatura in viaturas:
        nome = viatura.subcategoria.categoria.nome
        por_categoria[nome] = por_categoria.get(nome, 0) + 1
    return render(request, TEMPLATES + 'parque.html', {
        'parque': parque, 'viaturas': viaturas, 'por_categoria': por_categoria, 'gestor': gestor,
    })
