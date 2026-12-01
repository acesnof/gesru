"""Impedimentos/Funções/Cargos atribuídos: página e modais partilhados pelas secretarias.

Cada secretaria (SecPes, CCS, CompGE, BTm...) mantém as suas views e URLs, com a sua
permissão, e chama estas funções indicando as subunidades que gere.
"""
from django.db.models import Prefetch, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string

from modulos.administracao.models import ImpedimentoFuncaoCargo
from modulos.pessoas.vinculadas.models import PessoaVinculada, PessoaVinculadaImpedimentoFuncaoCargo

TEMPLATE_BASE = 'gestao/comum/gestao_efetivos/impedimentos_funcoes_cargos'
SITUACOES = ['Ativo']  # só militares/civis com situação atual «Ativo»
TODAS_SUBUNIDADES = ('CCS', 'CompGE', 'BTm/CCS', 'BTm/CTm', 'BTm/CTmAp')


def e_admin_administradores(user):
    return user.is_authenticated and user.groups.filter(name='ADMIN Administradores').exists()


def pessoas_da_area(subunidades):
    return (
        PessoaVinculada.objects.filter(
            user__pessoa_vinculada__conta_administrativa=False,
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso='Regimento de Transmissões',
            user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=subunidades,
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=SITUACOES,
        )
        .select_related(
            'user',
            'user__pessoa_vinculada_identificacao__posto_categoria_civil',
            'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
            'user__pessoa_vinculada_carreira_qualificacao__arma_servico',
            'user__pessoa_vinculada_colocacao__subunidade',
        )
        .prefetch_related(Prefetch(
            'user__pessoa_vinculada_impedimento_funcao_cargo',
            queryset=PessoaVinculadaImpedimentoFuncaoCargo.objects.select_related('funcao__dependencia')
            .order_by('funcao__ordem', 'pk'),
            to_attr='impedimentos_atribuidos',
        ))
        .order_by(
            'user__pessoa_vinculada_identificacao__situacao_atual__ordem',
            'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa',
            'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem',
        )
    )


def catalogo_impedimentos():
    return ImpedimentoFuncaoCargo.objects.select_related(
        'dependencia', 'chefe_servico__pessoa_vinculada',
        'chefe_servico__pessoa_vinculada_identificacao__posto_categoria_civil',
        'chefe_servico__pessoa_vinculada_identificacao__forma_prestacao_servico',
        'chefe_servico__pessoa_vinculada_identificacao__situacao_geral',
        'chefe_servico__pessoa_vinculada_carreira_qualificacao__arma_servico',
    ).order_by('ordem', 'pk')


def pagina(request, subunidades):
    return render(request, f'{TEMPLATE_BASE}/index.html', {
        'impedidos': pessoas_da_area(subunidades),
        'impedimentos': catalogo_impedimentos(),
        'pode_gerir_catalogo': e_admin_administradores(request.user),
    })


def _pessoa_da_area(subunidades, user_id):
    """A pessoa tem de pertencer à área da secretaria que a está a gerir."""
    return get_object_or_404(pessoas_da_area(subunidades), user_id=user_id)


def _resposta_form(request, form, pessoa, atribuicao=None):
    html = render_to_string(f'{TEMPLATE_BASE}/modals/_atribuicao_form.html', {
        'form': form, 'pessoa': pessoa, 'atribuicao': atribuicao,
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


def adicionar(request, subunidades, user_id):
    from modulos.gestao.forms import PessoaVinculadaImpedimentoFuncaoCargoForm
    pessoa = _pessoa_da_area(subunidades, user_id)
    if request.method == 'POST':
        form = PessoaVinculadaImpedimentoFuncaoCargoForm(request.POST)
        if form.is_valid():
            atribuicao = form.save(commit=False)
            atribuicao.user = pessoa.user
            atribuicao.save()
            return JsonResponse({'success': True, 'message': 'Impedimento/Função/Cargo adicionado.'})
    else:
        form = PessoaVinculadaImpedimentoFuncaoCargoForm()
    return _resposta_form(request, form, pessoa)


def editar(request, subunidades, user_id, pk):
    from modulos.gestao.forms import PessoaVinculadaImpedimentoFuncaoCargoForm
    pessoa = _pessoa_da_area(subunidades, user_id)
    atribuicao = get_object_or_404(PessoaVinculadaImpedimentoFuncaoCargo, user_id=pessoa.user_id, pk=pk)
    if request.method == 'POST':
        form = PessoaVinculadaImpedimentoFuncaoCargoForm(request.POST, instance=atribuicao)
        if form.is_valid():
            form.save()
            return JsonResponse({'success': True, 'message': 'Impedimento/Função/Cargo atualizado.'})
    else:
        form = PessoaVinculadaImpedimentoFuncaoCargoForm(instance=atribuicao)
    return _resposta_form(request, form, pessoa, atribuicao)


def apagar(request, subunidades, user_id, pk):
    pessoa = _pessoa_da_area(subunidades, user_id)
    atribuicao = get_object_or_404(
        PessoaVinculadaImpedimentoFuncaoCargo.objects.select_related('funcao__dependencia'),
        user_id=pessoa.user_id, pk=pk,
    )
    if request.method == 'POST':
        atribuicao.delete()
        return JsonResponse({'success': True, 'message': 'Impedimento/Função/Cargo removido.'})
    html = render_to_string(f'{TEMPLATE_BASE}/modals/_atribuicao_apagar.html', {
        'pessoa': pessoa, 'atribuicao': atribuicao,
    }, request=request)
    return JsonResponse({'success': False, 'html': html})
