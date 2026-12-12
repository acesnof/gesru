"""Gestão de Viaturas (Parque Auto da Unidade) — responsabilidade da Secção Logística.

Páginas: lista de viaturas e Administração (categorias/subcategorias e parques auto).
Os formulários abrem no modal AJAX comum (static/gestao/js/secform.js, botões data-sf-modal):
as views devolvem {success: False, html} para mostrar o modal e {success: True} para recarregar a página.
"""
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Count, Max, Prefetch
from django.http import HttpResponseRedirect, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.urls import reverse

from modulos.pessoas.vinculadas.models import PessoaVinculada
from modulos.unidade.decorators import admin_gestao_viaturas
from modulos.unidade.forms import ViaturaCategoriaForm, ViaturaForm, ViaturaParqueAutoForm, ViaturaSubcategoriaForm
from modulos.unidade.models import Viatura, ViaturaCategoria, ViaturaParqueAuto, ViaturaSubcategoria

TEMPLATES = 'unidade/gestao_viaturas/'

PESSOA_RELACOES = (
    'user',
    'user__pessoa_vinculada_identificacao__situacao_geral',
    'user__pessoa_vinculada_identificacao__posto_categoria_civil',
    'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
    'user__pessoa_vinculada_colocacao__subunidade',
    'user__pessoa_vinculada_carreira_qualificacao__arma_servico',
)


def _acesso(view):
    return login_required(login_url='/login/')(user_passes_test(admin_gestao_viaturas, login_url='/acesso_negado/')(view))


def _ajax(request):
    return request.headers.get('x-requested-with') == 'XMLHttpRequest'


def _modal(request, template, contexto):
    return JsonResponse({'success': False, 'html': render_to_string(TEMPLATES + 'modals/' + template, contexto, request=request)})


def _modal_apagar(request, titulo, pergunta, action='', detalhes=None, aviso='', bloquear=False):
    return _modal(request, 'apagar.html', {
        'titulo': titulo, 'pergunta': pergunta, 'action': action, 'detalhes': detalhes or [], 'aviso': aviso, 'bloquear': bloquear,
    })


def _formulario(request, form_class, template, titulo, action, instancia=None, initial=None, extra=None):
    """Mostra o formulário no modal (GET ou POST inválido) ou grava (POST válido)."""
    form = form_class(request.POST or None, request.FILES or None, instance=instancia, initial=initial)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _modal(request, template, {'form': form, 'titulo': titulo, 'action': action, 'objeto': instancia, **(extra or {})})


# ---------------------------------------------------------------- viaturas

@_acesso
def unidade_gestao_viaturas(request):
    viaturas = (
        Viatura.objects
        .select_related('subcategoria__categoria', 'parque')
        .order_by('subcategoria__categoria__ordem', 'subcategoria__categoria__nome', 'subcategoria__ordem', 'subcategoria__nome', 'nna', 'matricula')
    )
    viaturas = list(viaturas)

    # agrupar por categoria > subcategoria, como no SITVIAT
    grupos = []
    for viatura in viaturas:
        sub = viatura.subcategoria
        if not grupos or grupos[-1]['subcategoria'] != sub:
            grupos.append({'subcategoria': sub, 'categoria': sub.categoria, 'viaturas': [],
                           'nova_categoria': not grupos or grupos[-1]['categoria'] != sub.categoria})
        grupos[-1]['viaturas'].append(viatura)

    totais = {
        'total': len(viaturas),
        'ecosf': sum(1 for v in viaturas if v.atribuicao == Viatura.ECOSF),
        'cf': sum(1 for v in viaturas if v.atribuicao == Viatura.CF),
        'sem_parque': sum(1 for v in viaturas if not v.parque_id),
    }
    categorias = ViaturaCategoria.objects.annotate(n=Count('subcategorias__viaturas')).filter(n__gt=0)
    return render(request, TEMPLATES + 'index.html', {
        'grupos': grupos,
        'totais': totais,
        'categorias': categorias,
        'parques': ViaturaParqueAuto.objects.all(),
        'sem_subcategorias': not ViaturaSubcategoria.objects.exists(),
    })


@_acesso
def unidade_gestao_viaturas_adicionar(request):
    if not _ajax(request):
        return HttpResponseRedirect(reverse('unidade_gestao_viaturas'))
    return _formulario(request, ViaturaForm, 'viatura_form.html', 'Adicionar viatura', reverse('unidade_gestao_viaturas_adicionar'))


@_acesso
def unidade_gestao_viaturas_editar(request, pk):
    viatura = get_object_or_404(Viatura, pk=pk)
    if not _ajax(request):
        return HttpResponseRedirect(reverse('unidade_gestao_viaturas'))
    return _formulario(request, ViaturaForm, 'viatura_form.html', f'Editar viatura {viatura.matricula}',
                       reverse('unidade_gestao_viaturas_editar', args=[pk]), instancia=viatura)


@_acesso
def unidade_gestao_viaturas_apagar(request, pk):
    viatura = get_object_or_404(Viatura.objects.select_related('subcategoria__categoria', 'parque'), pk=pk)
    if request.method == 'POST':
        viatura.delete()
        return JsonResponse({'success': True}) if _ajax(request) else HttpResponseRedirect(reverse('unidade_gestao_viaturas'))
    if not _ajax(request):
        return HttpResponseRedirect(reverse('unidade_gestao_viaturas'))
    return _modal_apagar(
        request, 'Apagar viatura', 'Tem a certeza que pretende apagar esta viatura?',
        reverse('unidade_gestao_viaturas_apagar', args=[pk]),
        detalhes=[('Matrícula', viatura.matricula), ('Nomenclatura', viatura.nomenclatura),
                  ('Categoria', viatura.subcategoria), ('Parque Auto', viatura.parque or '—')],
    )


MANTER = 'manter'


@_acesso
def unidade_gestao_viaturas_atribuir_massa(request):
    """Atribui o parque auto (e, se pedido, ECOSF/CF) a várias viaturas de uma vez."""
    if not _ajax(request):
        return HttpResponseRedirect(reverse('unidade_gestao_viaturas'))
    fonte = request.POST if request.method == 'POST' else request.GET
    ids = [i for i in fonte.get('ids', '').split(',') if i.strip().isdigit()]
    viaturas = list(Viatura.objects.filter(pk__in=ids).select_related('subcategoria', 'parque')
                    .order_by('subcategoria__categoria__ordem', 'subcategoria__ordem', 'matricula'))
    parques = ViaturaParqueAuto.objects.all()
    escolha = {'parque': fonte.get('parque', MANTER), 'atribuicao': fonte.get('atribuicao', MANTER)}
    erro = ''
    if request.method == 'POST':
        parque = None
        if not viaturas:
            erro = 'Não há viaturas selecionadas.'
        elif escolha['parque'] == MANTER and escolha['atribuicao'] == MANTER:
            erro = 'Escolha o parque auto e/ou a atribuição a aplicar.'
        elif escolha['parque'] not in (MANTER, '') and not (escolha['parque'].isdigit() and (parque := parques.filter(pk=escolha['parque']).first())):
            erro = 'Escolha um parque auto da lista.'
        elif escolha['atribuicao'] not in (MANTER, '', Viatura.ECOSF, Viatura.CF):
            erro = 'Escolha uma atribuição da lista.'
        else:
            for viatura in viaturas:
                # gravar uma a uma para cada alteração ficar no histórico (auditlog)
                if escolha['parque'] != MANTER:
                    viatura.parque = parque
                if escolha['atribuicao'] != MANTER:
                    viatura.atribuicao = escolha['atribuicao'] or None
                viatura.save(update_fields=['parque', 'atribuicao'])
            return JsonResponse({'success': True})
    return _modal(request, 'atribuir_massa.html', {
        'viaturas': viaturas, 'ids': ','.join(str(v.pk) for v in viaturas), 'parques': parques,
        'escolha': escolha, 'erro': erro, 'MANTER': MANTER,
        'action': reverse('unidade_gestao_viaturas_atribuir_massa'),
    })


# ---------------------------------------------------------------- administração

@_acesso
def unidade_gestao_viaturas_administracao(request):
    categorias = (
        ViaturaCategoria.objects
        .annotate(n_viaturas=Count('subcategorias__viaturas'))
        .prefetch_related(Prefetch('subcategorias', queryset=ViaturaSubcategoria.objects.annotate(n_viaturas=Count('viaturas')).order_by('ordem', 'nome')))
    )
    parques = (
        ViaturaParqueAuto.objects
        .annotate(n_viaturas=Count('viaturas', distinct=True))
        .select_related(*('chefe__' + r for r in PESSOA_RELACOES))
        .prefetch_related(Prefetch('pessoal', queryset=PessoaVinculada.objects.select_related(*PESSOA_RELACOES)
                                   .order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')))
    )
    return render(request, TEMPLATES + 'administracao.html', {
        'categorias': categorias,
        'parques': parques,
        'n_subcategorias': ViaturaSubcategoria.objects.count(),
    })


@_acesso
def unidade_gestao_viaturas_categoria_adicionar(request):
    if not _ajax(request):
        return HttpResponseRedirect(reverse('unidade_gestao_viaturas_administracao'))
    proxima = (ViaturaCategoria.objects.aggregate(m=Max('ordem'))['m'] or 0) + 1
    return _formulario(request, ViaturaCategoriaForm, 'categoria_form.html', 'Adicionar categoria',
                       reverse('unidade_gestao_viaturas_categoria_adicionar'), initial={'ordem': proxima})


@_acesso
def unidade_gestao_viaturas_categoria_editar(request, pk):
    categoria = get_object_or_404(ViaturaCategoria, pk=pk)
    if not _ajax(request):
        return HttpResponseRedirect(reverse('unidade_gestao_viaturas_administracao'))
    return _formulario(request, ViaturaCategoriaForm, 'categoria_form.html', 'Editar categoria',
                       reverse('unidade_gestao_viaturas_categoria_editar', args=[pk]), instancia=categoria)


@_acesso
def unidade_gestao_viaturas_categoria_apagar(request, pk):
    categoria = get_object_or_404(ViaturaCategoria, pk=pk)
    n = categoria.subcategorias.count()
    if request.method == 'POST' and not n:
        categoria.delete()
        return JsonResponse({'success': True}) if _ajax(request) else HttpResponseRedirect(reverse('unidade_gestao_viaturas_administracao'))
    if not _ajax(request):
        return HttpResponseRedirect(reverse('unidade_gestao_viaturas_administracao'))
    if n:
        return _modal_apagar(request, 'Apagar categoria', f'Não é possível apagar a categoria «{categoria.nome}» porque tem {n} subcategoria(s).',
                             aviso='Apague ou mude primeiro as subcategorias desta categoria.', bloquear=True)
    return _modal_apagar(request, 'Apagar categoria', f'Tem a certeza que pretende apagar a categoria «{categoria.nome}»?',
                         reverse('unidade_gestao_viaturas_categoria_apagar', args=[pk]))


@_acesso
def unidade_gestao_viaturas_subcategoria_adicionar(request):
    if not _ajax(request):
        return HttpResponseRedirect(reverse('unidade_gestao_viaturas_administracao'))
    categoria = request.GET.get('categoria') or request.POST.get('categoria')
    initial = {}
    if categoria and str(categoria).isdigit():
        proxima = (ViaturaSubcategoria.objects.filter(categoria_id=categoria).aggregate(m=Max('ordem'))['m'] or 0) + 1
        initial = {'categoria': categoria, 'ordem': proxima}
    return _formulario(request, ViaturaSubcategoriaForm, 'categoria_form.html', 'Adicionar subcategoria',
                       reverse('unidade_gestao_viaturas_subcategoria_adicionar'), initial=initial)


@_acesso
def unidade_gestao_viaturas_subcategoria_editar(request, pk):
    subcategoria = get_object_or_404(ViaturaSubcategoria, pk=pk)
    if not _ajax(request):
        return HttpResponseRedirect(reverse('unidade_gestao_viaturas_administracao'))
    return _formulario(request, ViaturaSubcategoriaForm, 'categoria_form.html', 'Editar subcategoria',
                       reverse('unidade_gestao_viaturas_subcategoria_editar', args=[pk]), instancia=subcategoria)


@_acesso
def unidade_gestao_viaturas_subcategoria_apagar(request, pk):
    subcategoria = get_object_or_404(ViaturaSubcategoria.objects.select_related('categoria'), pk=pk)
    n = subcategoria.viaturas.count()
    if request.method == 'POST' and not n:
        subcategoria.delete()
        return JsonResponse({'success': True}) if _ajax(request) else HttpResponseRedirect(reverse('unidade_gestao_viaturas_administracao'))
    if not _ajax(request):
        return HttpResponseRedirect(reverse('unidade_gestao_viaturas_administracao'))
    if n:
        return _modal_apagar(request, 'Apagar subcategoria', f'Não é possível apagar a subcategoria «{subcategoria.nome}» porque tem {n} viatura(s).',
                             aviso='Mude primeiro a categoria dessas viaturas.', bloquear=True)
    return _modal_apagar(request, 'Apagar subcategoria', f'Tem a certeza que pretende apagar a subcategoria «{subcategoria.nome}» ({subcategoria.categoria})?',
                         reverse('unidade_gestao_viaturas_subcategoria_apagar', args=[pk]))


@_acesso
def unidade_gestao_viaturas_parque_adicionar(request):
    if not _ajax(request):
        return HttpResponseRedirect(reverse('unidade_gestao_viaturas_administracao') + '#parques')
    return _formulario(request, ViaturaParqueAutoForm, 'parque_form.html', 'Adicionar parque auto',
                       reverse('unidade_gestao_viaturas_parque_adicionar'))


@_acesso
def unidade_gestao_viaturas_parque_editar(request, pk):
    parque = get_object_or_404(ViaturaParqueAuto, pk=pk)
    if not _ajax(request):
        return HttpResponseRedirect(reverse('unidade_gestao_viaturas_administracao') + '#parques')
    return _formulario(request, ViaturaParqueAutoForm, 'parque_form.html', f'Editar parque auto {parque.abreviatura}',
                       reverse('unidade_gestao_viaturas_parque_editar', args=[pk]), instancia=parque)


@_acesso
def unidade_gestao_viaturas_parque_apagar(request, pk):
    parque = get_object_or_404(ViaturaParqueAuto, pk=pk)
    if request.method == 'POST':
        parque.delete()
        return JsonResponse({'success': True}) if _ajax(request) else HttpResponseRedirect(reverse('unidade_gestao_viaturas_administracao') + '#parques')
    if not _ajax(request):
        return HttpResponseRedirect(reverse('unidade_gestao_viaturas_administracao') + '#parques')
    n = parque.viaturas.count()
    return _modal_apagar(
        request, 'Apagar parque auto', f'Tem a certeza que pretende apagar o parque auto «{parque.nome}»?',
        reverse('unidade_gestao_viaturas_parque_apagar', args=[pk]),
        aviso=f'{n} viatura(s) atribuída(s) a este parque ficam sem parque.' if n else '',
    )
