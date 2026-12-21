"""Secretaria de Comando — Guias de Marcha (novo sistema) e pedidos recebidos da Área Individual."""
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.db.models import Count, Q
from django.http import Http404, HttpResponseRedirect, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone

from modulos.gestao.forms import DestinoGuiasMarchaForm
from modulos.gestao import guias_de_marcha_opcoes as opcoes
from modulos.gestao.guias_de_marcha import (
    AnulacaoForm, GuiaDeMarchaAssinanteForm, GuiaDeMarchaForm, avisar, identificacao_pessoa, valores_iniciais_do_pedido,
)
from modulos.permissoes import admin_comando_secr_cmd
from modulos.pessoas.vinculadas.models import (
    GuiaDeMarcha, GuiaDeMarchaAssinante, GuiaDeMarchaAviso, GuiaDeMarchaIndicacao, GuiaDeMarchaPedido, GuiaDeMarchaPessoa,
)

MODAL_CONFIRMAR = 'gestao/ai/gestao/guias_de_marcha/modals/_pedido_confirmar.html'
PASTA = 'gestao/comando/secr_cmd/gestao/guias_de_marcha/'


def secretaria(view):
    return login_required(login_url='/login/')(user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')(view))


# ------------------------------------------------------------------ Pedidos

def _pedidos_recebidos():
    """Só os pedidos efetivados (enviados); os rascunhos ficam na Área Individual de quem pede."""
    return GuiaDeMarchaPedido.objects.exclude(estado=GuiaDeMarchaPedido.ESTADO_RASCUNHO)


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_pedidos(request):
    # Vista «Pedidos por gerar GM» (por defeito) ou «Lista Pedidos Global» (filtrada por ano, por defeito o atual)
    vista = 'global' if request.GET.get('vista') == 'global' else 'por_gerar'
    ano_atual = timezone.localdate().year
    anos = sorted({ano_atual} | set(_pedidos_recebidos().exclude(ano__isnull=True).values_list('ano', flat=True)), reverse=True)
    try:
        ano = int(request.GET.get('ano') or ano_atual)
    except ValueError:
        ano = ano_atual
    pedidos = _pedidos_recebidos()
    if vista == 'global':
        pedidos = pedidos.filter(ano=ano)
    else:
        # Por gerar; e os já gerados enquanto as escalas não estiverem verificadas ou houver anulação por decidir
        pedidos = pedidos.filter(GuiaDeMarchaPedido.filtro_por_tratar())
    pedidos = (pedidos.select_related('titular', 'destino', 'criado_por__pessoa_vinculada', 'guia')
               .annotate(total_pessoas=Count('pessoas', distinct=True))
               .order_by('-criado_em', '-pk'))
    return render(request, PASTA + 'pedidos/index.html', {'pedidos': pedidos, 'vista': vista, 'anos': anos, 'ano': ano})


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_pedidos_ver(request, pk):
    pedido = get_object_or_404(_pedidos_recebidos().select_related('titular', 'destino', 'criado_por__pessoa_vinculada'), pk=pk)
    html = render_to_string('gestao/ai/gestao/guias_de_marcha/modals/_pedido_ver.html', {'pedido': pedido}, request=request)
    return JsonResponse({'success': True, 'html': html})


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_pedidos_anular(request, pk):
    """A Secretaria anula o pedido (a pedido de quem o fez ou por iniciativa própria)."""
    pedido = get_object_or_404(_pedidos_recebidos(), pk=pk, estado__in=GuiaDeMarchaPedido.ESTADOS_ANULAVEIS)
    guia = getattr(pedido, 'guia', None) if pedido.estado == GuiaDeMarchaPedido.ESTADO_GERADO else None
    form = AnulacaoForm(request.POST or None, obrigatorio=False, rotulo='Observações para quem pediu')
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            atualizados = GuiaDeMarchaPedido.objects.filter(pk=pedido.pk, estado__in=GuiaDeMarchaPedido.ESTADOS_ANULAVEIS).update(
                estado=GuiaDeMarchaPedido.ESTADO_ANULADO, anulado_em=timezone.now(), anulado_por=request.user,
                anulacao_observacoes=form.cleaned_data['texto'] or None)
            if atualizados:
                avisar([pedido.criado_por], GuiaDeMarchaAviso.TIPO_PEDIDO_ANULADO,
                       'O pedido de Guia de Marcha n.º {} ({}){} foi anulado pela Secretaria de Comando.'.format(
                           pedido.numero_ano, pedido.destino_nome,
                           ' e a Guia de Marcha n.º {}'.format(guia.numero_ano) if guia else ''), pedido=pedido)
        return JsonResponse({'success': bool(atualizados)})
    html = render_to_string(MODAL_CONFIRMAR, {
        'titulo': 'Anular pedido de Guia de Marcha',
        'pergunta': 'Pretende anular este pedido{}? Quem o fez é avisado na sua Área Individual.'.format(
            ' e a Guia de Marcha n.º {} (fica assinalada como anulada)'.format(guia.numero_ano) if guia else ''),
        'pedido': pedido, 'form': form, 'botao': 'anular',
        'action_url': reverse('comando_secr_cmd_gestao_guias_de_marcha_pedidos_anular', kwargs={'pk': pk}),
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_pedidos_recusar_anulacao(request, pk):
    pedido = get_object_or_404(_pedidos_recebidos(), pk=pk)
    if not pedido.anulacao_pendente:
        raise Http404('Não há pedido de anulação por decidir.')
    form = AnulacaoForm(request.POST or None, obrigatorio=False, rotulo='Observações para quem pediu')
    if request.method == 'POST' and form.is_valid():
        GuiaDeMarchaPedido.objects.filter(pk=pedido.pk).update(
            anulacao_recusada_em=timezone.now(), anulacao_observacoes=form.cleaned_data['texto'] or None)
        avisar([pedido.criado_por], GuiaDeMarchaAviso.TIPO_ANULACAO_RECUSADA,
               'A Secretaria de Comando recusou a anulação do pedido de Guia de Marcha n.º {}.'.format(pedido.numero_ano),
               pedido=pedido)
        return JsonResponse({'success': True})
    html = render_to_string(MODAL_CONFIRMAR, {
        'titulo': 'Recusar a anulação do pedido',
        'pergunta': 'O pedido mantém-se e quem o fez é avisado na sua Área Individual.',
        'pedido': pedido, 'form': form, 'botao': 'recusar',
        'action_url': reverse('comando_secr_cmd_gestao_guias_de_marcha_pedidos_recusar_anulacao', kwargs={'pk': pk}),
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_pedidos_escalas(request, pk):
    """Verificação do pessoal do pedido nas Escalas de Serviço (modal com a checkbox «Verificado»)."""
    pedido = get_object_or_404(_pedidos_recebidos().select_related('titular', 'destino', 'escalas_verificado_por__pessoa_vinculada'), pk=pk)
    if request.method == 'POST':
        verificado = request.POST.get('escalas_verificado') == 'on'
        GuiaDeMarchaPedido.objects.filter(pk=pedido.pk).update(
            escalas_verificado=verificado,
            escalas_verificado_em=timezone.now() if verificado else None,
            escalas_verificado_por=request.user if verificado else None)
        return JsonResponse({'success': True})
    html = render_to_string(PASTA + 'pedidos/modals/_escalas.html', {
        'pedido': pedido,
        'pessoas': pedido.pessoas.order_by('ordem'),
        'action_url': reverse('comando_secr_cmd_gestao_guias_de_marcha_pedidos_escalas', kwargs={'pk': pk}),
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


# ------------------------------------------------------------------ Guias de Marcha

def _guias_relacionadas_por_destino():
    """Ids das guias que já estão numa relação, por destino (para os selos da Distribuição Interna)."""
    from modulos.pessoas.vinculadas.models import GuiaDeMarchaRelacao
    chaves = {GuiaDeMarchaRelacao.DESTINO_SECPES: 'secpes', GuiaDeMarchaRelacao.DESTINO_FIN: 'fin',
              GuiaDeMarchaRelacao.DESTINO_FIN_VP: 'fin_vp'}
    resultado = {c: set() for c in chaves.values()}
    for destino, guia_id in GuiaDeMarchaRelacao.guias.through.objects.values_list('guiademarcharelacao__destino', 'guiademarcha_id'):
        resultado[chaves[destino]].add(guia_id)
    return resultado


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha(request):
    anos = list(GuiaDeMarcha.objects.order_by('-ano').values_list('ano', flat=True).distinct())
    ano_atual = timezone.localdate().year
    if ano_atual not in anos:
        anos.insert(0, ano_atual)
    try:
        ano = int(request.GET.get('ano') or ano_atual)
    except ValueError:
        ano = ano_atual
    guias = (
        GuiaDeMarcha.objects.filter(ano=ano)
        .prefetch_related('requisicoes_transporte')
        .select_related('destino', 'pedido', 'titular', 'pedido_vp', 'titular__user__pessoa_vinculada_identificacao__posto_categoria_civil', 'titular__user__pessoa_vinculada_identificacao__forma_prestacao_servico', 'titular__user__pessoa_vinculada_identificacao__situacao_geral', 'titular__user__pessoa_vinculada_carreira_qualificacao__arma_servico')
        .annotate(total_adicionais=Count('pessoas', filter=Q(pessoas__tipo=GuiaDeMarchaPessoa.TIPO_ADICIONAL)))
        .order_by('-numero')
    )
    context = {
        'guias': guias, 'anos': anos, 'ano': ano,
        'pedidos_por_gerar': GuiaDeMarchaPedido.objects.filter(GuiaDeMarchaPedido.filtro_por_tratar()).count(),
        'relacionadas': _guias_relacionadas_por_destino(),
    }
    return render(request, PASTA + 'index.html', context)


def _linhas_post(request, prefixo):
    ids = request.POST.getlist(prefixo + '_pessoa')
    notas = request.POST.getlist(prefixo + '_nota')
    return [{'pessoa': int(i), 'nota': notas[n] if n < len(notas) else ''} for n, i in enumerate(ids) if str(i).isdigit()]


def _formulario_guia(request, guia=None, pedido=None):
    iniciais, adicionais, averbamentos, indicacoes = ({}, [], [], [])
    if pedido is not None and guia is None:
        iniciais, adicionais, averbamentos, indicacoes = valores_iniciais_do_pedido(pedido)
    elif guia is not None:
        adicionais = [{'pessoa': p.pessoa_id, 'nota': p.nota} for p in guia.pessoas_adicionais()]
        averbamentos = [{'pessoa': p.pessoa_id, 'nota': p.nota} for p in guia.averbamentos()]
        indicacoes = list(guia.indicacoes.values_list('texto', flat=True))

    form = GuiaDeMarchaForm(request.POST or None, instance=guia, initial=iniciais)
    if request.method == 'POST':
        if form.is_valid():
            guia = form.save(criado_por=request.user, pedido=pedido)
            url = reverse('comando_secr_cmd_gestao_guias_de_marcha_editar', kwargs={'pk': guia.pk}) + '?gravada=1'
            if getattr(form, 'numero_pedido', None) and form.numero_pedido != guia.numero:
                url += '&numero_ocupado={}'.format(form.numero_pedido)  # o número escolhido já estava atribuído
            return HttpResponseRedirect(url)
        adicionais, averbamentos = _linhas_post(request, 'adicional'), _linhas_post(request, 'averbamento')
        indicacoes = [t for t in request.POST.getlist('indicacoes') if t.strip()]

    pedido = pedido or (guia.pedido if guia else None)
    context = {
        'form': form,
        'guia': guia,
        'pedido': pedido,
        'ano': guia.ano if guia else form.ano,
        'pessoas': [{'id': p.pk, 'text': identificacao_pessoa(p)} for p in form.pessoas_validas],
        'adicionais': adicionais,
        'averbamentos': averbamentos,
        'indicacoes': indicacoes,
        'maximos': {'adicional': GuiaDeMarchaPessoa.MAXIMO[GuiaDeMarchaPessoa.TIPO_ADICIONAL],
                    'averbamento': GuiaDeMarchaPessoa.MAXIMO[GuiaDeMarchaPessoa.TIPO_AVERBAMENTO],
                    'indicacoes': GuiaDeMarchaIndicacao.MAXIMO},
        'assinantes': _assinantes_json(),
        'gravada': request.GET.get('gravada') == '1',
        'numero_ocupado': request.GET.get('numero_ocupado'),
    }
    return render(request, PASTA + 'form.html', context)


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_adicionar(request):
    return _formulario_guia(request)


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_pedidos_gerar(request, pk):
    pedido = get_object_or_404(GuiaDeMarchaPedido, pk=pk)
    if pedido.estado == GuiaDeMarchaPedido.ESTADO_GERADO and getattr(pedido, 'guia', None):
        return HttpResponseRedirect(reverse('comando_secr_cmd_gestao_guias_de_marcha_editar', kwargs={'pk': pedido.guia.pk}))
    if pedido.estado != GuiaDeMarchaPedido.ESTADO_ENVIADO:
        raise Http404('Só se gera a Guia de Marcha de pedidos enviados e não anulados.')
    return _formulario_guia(request, pedido=pedido)


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_editar(request, pk):
    return _formulario_guia(request, guia=get_object_or_404(GuiaDeMarcha, pk=pk))


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_imprimir(request, pk):
    guia = get_object_or_404(GuiaDeMarcha.objects.select_related('destino', 'titular'), pk=pk)
    return render(request, 'gestao/guias_de_marcha/imprimir.html', {
        'guia': guia, 'editar_url': reverse('comando_secr_cmd_gestao_guias_de_marcha_editar', kwargs={'pk': pk}),
    })


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_apagar(request, pk):
    guia = get_object_or_404(GuiaDeMarcha, pk=pk)
    if request.method == 'POST':
        with transaction.atomic():
            if guia.pedido_id:
                # O pedido volta a ficar por gerar (um pedido anulado continua anulado)
                GuiaDeMarchaPedido.objects.filter(pk=guia.pedido_id, estado=GuiaDeMarchaPedido.ESTADO_GERADO).update(
                    estado=GuiaDeMarchaPedido.ESTADO_ENVIADO)
            guia.delete()
        return JsonResponse({'success': True})
    html = render_to_string('gestao/em/seclog/modals/_apagar.html', {
        'titulo': 'Apagar Guia de Marcha',
        'pergunta': 'Tem a certeza que pretende apagar a Guia de Marcha n.º {} ({})?{}'.format(
            guia.numero_ano, guia.titular_identificacao,
            ' O pedido de origem volta a ficar por gerar.' if guia.pedido_id else ''),
        'action_url': reverse('comando_secr_cmd_gestao_guias_de_marcha_apagar', kwargs={'pk': pk}),
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


# ------------------------------------------------------------------ Destinos e quem assina (modais)

@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_destino_adicionar(request):
    form = DestinoGuiasMarchaForm(request.POST or None, initial={'nome': request.GET.get('nome', '')})
    for nome, campo in form.fields.items():
        campo.widget.attrs.setdefault('class', 'form-select' if nome == 'distancia_vap' else 'form-control')
    if request.method == 'POST' and form.is_valid():
        destino = form.save()
        return JsonResponse({'success': True, 'id': destino.pk, 'nome': str(destino)})
    html = render_to_string(PASTA + 'modals/_destino_form.html', {'form': form}, request=request)
    return JsonResponse({'success': False, 'html': html})


def _assinantes_json():
    return [{'id': a.pk, 'text': ' · '.join(p for p in (a.delegacao, a.funcao, '{} ({})'.format(a.nome, a.posto)) if p),
             'delegacao': a.delegacao, 'funcao': a.funcao, 'nome': a.nome, 'posto': a.posto, 'ativo': a.ativo}
            for a in GuiaDeMarchaAssinante.objects.order_by('-ativo', 'nome')]


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_assinantes(request):
    """Modal de gestão de quem assina: criar, editar, apagar e escolher o que está em uso."""
    editar = None
    form = GuiaDeMarchaAssinanteForm()
    if request.method == 'POST':
        acao = request.POST.get('acao')
        alvo = GuiaDeMarchaAssinante.objects.filter(pk=request.POST.get('pk') or 0).first()
        if acao == 'ativar' and alvo:
            alvo.ativo = True
            alvo.save()
        elif acao == 'apagar' and alvo:
            alvo.delete()
        elif acao == 'editar' and alvo:
            editar, form = alvo, GuiaDeMarchaAssinanteForm(instance=alvo)
        elif acao == 'gravar':
            form = GuiaDeMarchaAssinanteForm(request.POST, instance=alvo)
            if form.is_valid():
                assinante = form.save(commit=False)
                if not GuiaDeMarchaAssinante.objects.exclude(pk=assinante.pk).filter(ativo=True).exists():
                    assinante.ativo = True  # o primeiro fica logo em uso
                assinante.save()
                form = GuiaDeMarchaAssinanteForm()
            else:
                editar = alvo
    html = render_to_string(PASTA + 'modals/_assinantes.html', {
        'assinantes': GuiaDeMarchaAssinante.objects.order_by('-ativo', 'nome'),
        'form': form, 'editar': editar, 'postos': [p for p, _ in opcoes.POSTO_DE_QUEM_ASSINA],
    }, request=request)
    return JsonResponse({'success': True, 'html': html, 'assinantes': _assinantes_json()})


# ------------------------------------------------------------------ Pedido de VP (Viatura Própria)
from modulos.gestao import guias_de_marcha_vp as vp_vistas  # noqa: E402


def _ctx_vp_secretaria(guia):
    pk = guia.pk
    return {
        'base': 'comando',
        'sempre_editavel': True,
        'permitir_distancia': True,
        'urls': {
            'voltar': reverse('comando_secr_cmd_gestao_guias_de_marcha') + '?ano={}'.format(guia.ano),
            'form': reverse('comando_secr_cmd_gestao_guias_de_marcha_vp', kwargs={'pk': pk}),
            'apagar': reverse('comando_secr_cmd_gestao_guias_de_marcha_vp_apagar', kwargs={'pk': pk}),
            'imprimir': reverse('comando_secr_cmd_gestao_guias_de_marcha_vp_imprimir', kwargs={'pk': pk}),
            'autorizacao': reverse('comando_secr_cmd_gestao_guias_de_marcha_vp_autorizacao', kwargs={'pk': pk}),
        },
    }


def _guia(pk):
    return get_object_or_404(GuiaDeMarcha.objects.select_related('destino__distancia_vap', 'titular__user'), pk=pk)


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_vp(request, pk):
    guia = _guia(pk)
    return vp_vistas.vp_formulario(request, guia, _ctx_vp_secretaria(guia))


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_vp_apagar(request, pk):
    guia = _guia(pk)
    return vp_vistas.vp_apagar(request, guia, _ctx_vp_secretaria(guia))


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_vp_imprimir(request, pk):
    guia = _guia(pk)
    return vp_vistas.vp_imprimir(request, guia, _ctx_vp_secretaria(guia))


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_vp_autorizacao(request, pk):
    guia = _guia(pk)
    return vp_vistas.vp_autorizacao(request, guia, _ctx_vp_secretaria(guia))


# ------------------------------------------------------------------ Gestão de Destinos e Distâncias (página própria)
from modulos.administracao.models import DestinoGuiasMarcha, DestinoGuiasMarchaDistancias  # noqa: E402
from modulos.gestao.forms import DestinoGuiasMarchaDistanciasForm  # noqa: E402


def _form_modal(request, form, titulo, action_url):
    html = render_to_string('gestao/em/seclog/modals/_form.html', {
        'form': form, 'titulo': titulo, 'action_url': action_url,
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


def _utilizacoes_destino(destino):
    """Registos que usam o destino (guias antigas e novas, guias externas, sinopses e pedidos)."""
    usos = []
    for relacao in destino._meta.related_objects:
        total = relacao.related_model.objects.filter(**{relacao.field.name: destino}).count()
        if total:
            usos.append('{} {}'.format(total, relacao.related_model._meta.verbose_name_plural))
    return usos


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_destinos(request):
    destinos = DestinoGuiasMarcha.objects.select_related('distancia_vap').order_by('nome')
    distancias = DestinoGuiasMarchaDistancias.objects.annotate(total_destinos=Count('destinoguiasmarcha')).order_by('destino')
    return render(request, PASTA + 'destinos/index.html', {
        'destinos': destinos, 'distancias': distancias, 'separador': request.GET.get('separador') or 'destinos',
    })


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_destinos_editar(request, pk):
    destino = get_object_or_404(DestinoGuiasMarcha, pk=pk)
    form = DestinoGuiasMarchaForm(request.POST or None, instance=destino)
    for nome, campo in form.fields.items():
        campo.widget.attrs.setdefault('class', 'form-select' if nome == 'distancia_vap' else 'form-control')
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    html = render_to_string(PASTA + 'modals/_destino_form.html', {
        'form': form, 'titulo': 'Editar destino',
        'action_url': reverse('comando_secr_cmd_gestao_guias_de_marcha_destinos_editar', kwargs={'pk': pk}),
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_destinos_apagar(request, pk):
    destino = get_object_or_404(DestinoGuiasMarcha, pk=pk)
    usos = _utilizacoes_destino(destino)
    if request.method == 'POST':
        if not usos:
            destino.delete()
        return JsonResponse({'success': True})
    html = render_to_string('gestao/em/seclog/modals/_apagar.html', {
        'titulo': 'Apagar destino',
        'pergunta': 'Tem a certeza que pretende apagar o destino «{}»?'.format(destino.nome),
        'bloquear': bool(usos),
        # apagar um destino usado apagaria também as guias antigas que o usam: não se permite
        'aviso': 'Não pode ser apagado: está a ser usado em {}.'.format(', '.join(usos)) if usos else '',
        'action_url': reverse('comando_secr_cmd_gestao_guias_de_marcha_destinos_apagar', kwargs={'pk': pk}),
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_distancias_adicionar(request):
    form = DestinoGuiasMarchaDistanciasForm(request.POST or None)
    form.fields['distancia'].widget.attrs.setdefault('class', 'form-control')
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _form_modal(request, form, 'Adicionar distância', reverse('comando_secr_cmd_gestao_guias_de_marcha_distancias_adicionar'))


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_distancias_editar(request, pk):
    distancia = get_object_or_404(DestinoGuiasMarchaDistancias, pk=pk)
    form = DestinoGuiasMarchaDistanciasForm(request.POST or None, instance=distancia)
    form.fields['distancia'].widget.attrs.setdefault('class', 'form-control')
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _form_modal(request, form, 'Editar distância',
                       reverse('comando_secr_cmd_gestao_guias_de_marcha_distancias_editar', kwargs={'pk': pk}))


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_distancias_apagar(request, pk):
    distancia = get_object_or_404(DestinoGuiasMarchaDistancias, pk=pk)
    if request.method == 'POST':
        distancia.delete()
        return JsonResponse({'success': True})
    total = DestinoGuiasMarcha.objects.filter(distancia_vap=distancia).count()
    html = render_to_string('gestao/em/seclog/modals/_apagar.html', {
        'titulo': 'Apagar distância',
        'pergunta': 'Tem a certeza que pretende apagar a distância «{}»?'.format(distancia),
        'aviso': 'Está associada a {} destino(s), que ficam sem distância (o valor da VP deixa de ser calculado).'.format(total) if total else '',
        'action_url': reverse('comando_secr_cmd_gestao_guias_de_marcha_distancias_apagar', kwargs={'pk': pk}),
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


# ------------------------------------------------------------------ Opções editáveis (Entidade (h) e Atividade do PA (i))
from modulos.gestao.guias_de_marcha import GuiaDeMarchaOpcaoForm  # noqa: E402
from modulos.pessoas.vinculadas.models import GuiaDeMarchaOpcao  # noqa: E402

OPCOES_CAMPOS = {GuiaDeMarchaOpcao.TIPO_ENTIDADE: 'entidade_suporta_custos', GuiaDeMarchaOpcao.TIPO_ATIVIDADE: 'atividade_pa'}


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_opcoes(request, tipo):
    """Modal de gestão de uma lista de opções: adicionar, editar e apagar."""
    if tipo not in OPCOES_CAMPOS:
        raise Http404()
    editar = None
    form = GuiaDeMarchaOpcaoForm(tipo=tipo, initial={'ordem': (GuiaDeMarchaOpcao.objects.filter(tipo=tipo).count())})
    if request.method == 'POST':
        acao = request.POST.get('acao')
        alvo = GuiaDeMarchaOpcao.objects.filter(tipo=tipo, pk=request.POST.get('pk') or 0).first()
        if acao == 'apagar' and alvo:
            alvo.delete()  # as guias já gravadas guardam o texto e não são afetadas
        elif acao == 'editar' and alvo:
            editar, form = alvo, GuiaDeMarchaOpcaoForm(instance=alvo, tipo=tipo)
        elif acao == 'gravar':
            form = GuiaDeMarchaOpcaoForm(request.POST, instance=alvo or GuiaDeMarchaOpcao(tipo=tipo), tipo=tipo)
            if form.is_valid():
                form.save()
                form = GuiaDeMarchaOpcaoForm(tipo=tipo, initial={'ordem': GuiaDeMarchaOpcao.objects.filter(tipo=tipo).count()})
            else:
                editar = alvo
    html = render_to_string(PASTA + 'modals/_opcoes.html', {
        'tipo': tipo, 'titulo': dict(GuiaDeMarchaOpcao.TIPOS)[tipo],
        'opcoes': GuiaDeMarchaOpcao.objects.filter(tipo=tipo), 'form': form, 'editar': editar,
    }, request=request)
    return JsonResponse({'success': True, 'html': html, 'campo': OPCOES_CAMPOS[tipo],
                         'opcoes': list(GuiaDeMarchaOpcao.objects.filter(tipo=tipo).values_list('valor', flat=True))})
