"""Área Individual — Guias de Marcha (novo sistema): guias recebidas, pedidos, envio e anulação."""
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Count, Q
from django.http import Http404, HttpResponseRedirect, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone

from modulos.gestao.guias_de_marcha import (
    AnulacaoForm, GuiaDeMarchaPedidoForm, guias_do_utilizador, linha_pessoa, pessoas_guia_de_marcha,
)
from modulos.pessoas.vinculadas.models import GuiaDeMarcha, GuiaDeMarchaAviso, GuiaDeMarchaPedido, PessoaVinculada

SEPARADOR_PEDIDOS = 'pedidos'
MODAL_CONFIRMAR = 'gestao/ai/gestao/guias_de_marcha/modals/_pedido_confirmar.html'


def _pessoa_do_utilizador(user):
    return PessoaVinculada.objects.filter(user=user).first()


def _pedidos_visiveis(user):
    """Pedidos feitos pelo utilizador ou em seu nome."""
    return GuiaDeMarchaPedido.objects.filter(Q(criado_por=user) | Q(titular__user=user)).distinct()


def _pedido_do_utilizador(request, pk):
    return get_object_or_404(GuiaDeMarchaPedido, pk=pk, criado_por=request.user)


def _pedido_editavel(request, pk):
    pedido = _pedido_do_utilizador(request, pk)
    if not pedido.pode_ser_alterado:
        raise Http404('O pedido já foi enviado para a Secretaria de Comando.')
    return pedido


def _url_lista(separador=SEPARADOR_PEDIDOS, ano=None):
    url = '{}?separador={}'.format(reverse('area_individual_gestao_guias_de_marcha'), separador)
    return url + '&ano={}'.format(ano) if ano else url


@login_required(login_url='/login/')
def area_individual_gestao_guias_de_marcha(request):
    # Filtro por ano (por defeito, o ano atual): os pedidos pelo ano do pedido, as guias pelo ano da guia
    ano_atual = timezone.localdate().year
    todos_pedidos = _pedidos_visiveis(request.user)
    todas_guias = guias_do_utilizador(request.user)
    anos = sorted(
        {ano_atual} | set(todos_pedidos.exclude(ano__isnull=True).values_list('ano', flat=True))
        | set(todas_guias.values_list('ano', flat=True)),
        reverse=True,
    )
    try:
        ano = int(request.GET.get('ano') or ano_atual)
    except ValueError:
        ano = ano_atual
    pedidos = (
        todos_pedidos.filter(ano=ano)
        .select_related('titular', 'destino', 'criado_por__pessoa_vinculada', 'guia')
        .annotate(total_pessoas=Count('pessoas', distinct=True))
        .order_by('-criado_em')
    )
    guias = list(todas_guias.filter(ano=ano).select_related('destino', 'titular', 'pedido_vp', 'pedido').order_by('-numero'))
    for guia in guias:
        guia.pode_criar_vp = guia.titular.user_id == request.user.id  # o pedido de VP é do titular
    avisos = list(GuiaDeMarchaAviso.objects.filter(user=request.user, lido_em__isnull=True).select_related('guia'))
    if avisos:
        # Ao abrir a página, os avisos ficam vistos (deixam de aparecer no sino), mas destacam-se ainda desta vez
        GuiaDeMarchaAviso.objects.filter(pk__in=[a.pk for a in avisos]).update(lido_em=timezone.now())
    guias_novas = {a.guia_id for a in avisos if a.guia_id}
    separador = request.GET.get('separador') or ('guias' if guias or not pedidos else SEPARADOR_PEDIDOS)
    context = {
        'pedidos': pedidos,
        'guias': guias,
        'guias_novas': guias_novas,
        'avisos': avisos,
        'separador': separador,
        'anos': anos,
        'ano': ano,
        'pode_pedir': _pessoa_do_utilizador(request.user) is not None,
    }
    return render(request, 'gestao/ai/gestao/guias_de_marcha/index.html', context)


@login_required(login_url='/login/')
def area_individual_gestao_guias_de_marcha_imprimir(request, pk):
    guia = get_object_or_404(guias_do_utilizador(request.user), pk=pk)
    return render(request, 'gestao/guias_de_marcha/imprimir.html', {'guia': guia, 'voltar_url': _url_lista('guias')})


def _formulario_pedido(request, pedido=None, em_nome_proprio=True):
    pessoa_utilizador = _pessoa_do_utilizador(request.user)
    form = GuiaDeMarchaPedidoForm(request.POST or None, instance=pedido, em_nome_proprio=em_nome_proprio,
                                  pessoa_utilizador=pessoa_utilizador)
    if request.method == 'POST' and form.is_valid():
        form.save(criado_por=request.user)
        return HttpResponseRedirect(_url_lista())

    pessoas = list(pessoas_guia_de_marcha())
    if request.method == 'POST':
        selecionadas = [p.pk for p in form.pessoas_adicionais]
        indicacoes = form.indicacoes
    elif pedido is not None:
        selecionadas = [i for i in pedido.pessoas.order_by('ordem').values_list('pessoa_id', flat=True)
                        if i != pedido.titular_id]
        indicacoes = list(pedido.indicacoes.order_by('ordem').values_list('texto', flat=True))
    else:
        selecionadas, indicacoes = [], []

    if em_nome_proprio:
        titular = pessoa_utilizador
    else:
        titular = form.cleaned_data.get('titular') if form.is_bound and hasattr(form, 'cleaned_data') else (pedido.titular if pedido else None)

    context = {
        'form': form,
        'pedido': pedido,
        'em_nome_proprio': em_nome_proprio,
        'pessoas': [linha_pessoa(p) for p in pessoas],
        'pessoas_selecionadas': selecionadas,
        'titular_linha': linha_pessoa(titular) if titular else None,
        'indicacoes': indicacoes,
    }
    return render(request, 'gestao/ai/gestao/guias_de_marcha/pedido_form.html', context)


@login_required(login_url='/login/')
def area_individual_gestao_guias_de_marcha_pedido_adicionar(request):
    em_nome_proprio = request.GET.get('em_nome') != 'outro'
    if em_nome_proprio and _pessoa_do_utilizador(request.user) is None:
        raise Http404('O seu utilizador não tem ficha de pessoa vinculada.')
    return _formulario_pedido(request, em_nome_proprio=em_nome_proprio)


@login_required(login_url='/login/')
def area_individual_gestao_guias_de_marcha_pedido_editar(request, pk):
    pedido = _pedido_editavel(request, pk)
    # Mantém o modo com que o pedido foi criado: em nome próprio só se o titular for quem o criou.
    em_nome_proprio = pedido.titular.user_id == request.user.id
    return _formulario_pedido(request, pedido=pedido, em_nome_proprio=em_nome_proprio)


@login_required(login_url='/login/')
def area_individual_gestao_guias_de_marcha_pedido_ver(request, pk):
    pedido = get_object_or_404(
        _pedidos_visiveis(request.user).select_related('titular', 'destino', 'criado_por__pessoa_vinculada'), pk=pk)
    html = render_to_string('gestao/ai/gestao/guias_de_marcha/modals/_pedido_ver.html', {'pedido': pedido}, request=request)
    return JsonResponse({'success': True, 'html': html})


@login_required(login_url='/login/')
def area_individual_gestao_guias_de_marcha_pedido_apagar(request, pk):
    pedido = _pedido_editavel(request, pk)
    if request.method == 'POST':
        pedido.delete()
        return JsonResponse({'success': True})
    html = render_to_string(MODAL_CONFIRMAR, {
        'titulo': 'Apagar pedido de Guia de Marcha',
        'pergunta': 'Tem a certeza que pretende apagar este pedido de Guia de Marcha?',
        'pedido': pedido,
        'action_url': reverse('area_individual_gestao_guias_de_marcha_pedido_apagar', kwargs={'pk': pk}),
        'botao': 'apagar',
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


@login_required(login_url='/login/')
def area_individual_gestao_guias_de_marcha_pedido_efetivar(request, pk):
    pedido = _pedido_editavel(request, pk)
    if request.method == 'POST':
        with transaction.atomic():
            atualizados = GuiaDeMarchaPedido.objects.filter(
                pk=pedido.pk, estado=GuiaDeMarchaPedido.ESTADO_RASCUNHO,
            ).update(estado=GuiaDeMarchaPedido.ESTADO_ENVIADO, enviado_em=timezone.now())
        return JsonResponse({'success': bool(atualizados)})
    html = render_to_string(MODAL_CONFIRMAR, {
        'titulo': 'Efetivar pedido de Guia de Marcha',
        'pergunta': 'Pretende efetivar este pedido de Guia de Marcha e enviá-lo para a Secretaria de Comando? '
                    'Depois de enviado deixa de poder ser alterado ou apagado.',
        'pedido': pedido,
        'action_url': reverse('area_individual_gestao_guias_de_marcha_pedido_efetivar', kwargs={'pk': pk}),
        'botao': 'efetivar',
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


@login_required(login_url='/login/')
def area_individual_gestao_guias_de_marcha_pedido_anulacao(request, pk):
    """Quem fez o pedido (já enviado) pede à Secretaria de Comando que o anule."""
    pedido = _pedido_do_utilizador(request, pk)
    if not pedido.pode_pedir_anulacao:
        raise Http404('Este pedido não pode ser anulado.')
    form = AnulacaoForm(request.POST or None, rotulo='Motivo do pedido de anulação')
    if request.method == 'POST' and form.is_valid():
        atualizados = GuiaDeMarchaPedido.objects.filter(
            pk=pedido.pk, estado__in=GuiaDeMarchaPedido.ESTADOS_ANULAVEIS, anulacao_pedida_em__isnull=True,
        ).update(anulacao_pedida_em=timezone.now(), anulacao_motivo=form.cleaned_data['texto'])
        return JsonResponse({'success': bool(atualizados)})
    html = render_to_string(MODAL_CONFIRMAR, {
        'titulo': 'Pedir a anulação do pedido de Guia de Marcha',
        'pergunta': 'O pedido de anulação segue para a Secretaria de Comando, que decide se o pedido{} é anulado.'.format(
            ' e a Guia de Marcha n.º {} já gerada'.format(pedido.guia.numero_ano)
            if pedido.estado == GuiaDeMarchaPedido.ESTADO_GERADO and getattr(pedido, 'guia', None) else ''),
        'pedido': pedido,
        'form': form,
        'action_url': reverse('area_individual_gestao_guias_de_marcha_pedido_anulacao', kwargs={'pk': pk}),
        'botao': 'anulacao',
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


# ------------------------------------------------------------------ Pedido de VP (Viatura Própria)
from modulos.gestao import guias_de_marcha_vp as vp_vistas  # noqa: E402


def _ctx_vp_ai(guia):
    pk = guia.pk
    return {
        'base': 'ai',
        'sempre_editavel': False,
        'urls': {
            'voltar': _url_lista('guias'),
            'form': reverse('area_individual_gestao_guias_de_marcha_vp', kwargs={'pk': pk}),
            'apagar': reverse('area_individual_gestao_guias_de_marcha_vp_apagar', kwargs={'pk': pk}),
            'imprimir': reverse('area_individual_gestao_guias_de_marcha_vp_imprimir', kwargs={'pk': pk}),
            'autorizacao': reverse('area_individual_gestao_guias_de_marcha_vp_autorizacao', kwargs={'pk': pk}),
        },
    }


def _guia_do_titular(request, pk):
    """O pedido de VP é do titular da guia (quem conduz a viatura própria)."""
    return get_object_or_404(GuiaDeMarcha.objects.select_related('destino__distancia_vap', 'titular__user'),
                             pk=pk, titular__user=request.user)


@login_required(login_url='/login/')
def area_individual_gestao_guias_de_marcha_vp(request, pk):
    guia = _guia_do_titular(request, pk)
    return vp_vistas.vp_formulario(request, guia, _ctx_vp_ai(guia))


@login_required(login_url='/login/')
def area_individual_gestao_guias_de_marcha_vp_apagar(request, pk):
    guia = _guia_do_titular(request, pk)
    return vp_vistas.vp_apagar(request, guia, _ctx_vp_ai(guia))


@login_required(login_url='/login/')
def area_individual_gestao_guias_de_marcha_vp_imprimir(request, pk):
    guia = get_object_or_404(guias_do_utilizador(request.user), pk=pk)
    return vp_vistas.vp_imprimir(request, guia, _ctx_vp_ai(guia))


@login_required(login_url='/login/')
def area_individual_gestao_guias_de_marcha_vp_autorizacao(request, pk):
    guia = get_object_or_404(guias_do_utilizador(request.user), pk=pk)
    return vp_vistas.vp_autorizacao(request, guia, _ctx_vp_ai(guia))
