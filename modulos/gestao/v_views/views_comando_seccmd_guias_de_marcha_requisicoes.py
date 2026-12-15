"""Secretaria de Comando — Requisições de Transporte e Relações de Guias de Marcha (novo sistema).

Independentes das versões antigas; a mecânica é a mesma."""
from django.contrib import messages
from django.db import transaction
from django.db.models import Count
from django.http import Http404, HttpResponseRedirect, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone

from modulos.administracao.models import FeriadosGlobal
from modulos.gestao.guias_de_marcha_requisicoes import (
    GuiaDeMarchaRequisicaoTransporteForm, GuiaDeMarchaRequisicaoTransporteImprimirForm, guia_tem_requisicao, guias_elegiveis,
    guias_relacionadas, proximo_numero_requisicao, valores_iniciais_da_guia,
)
from modulos.gestao.v_views.views_comando_seccmd_guias_de_marcha import secretaria
from modulos.pessoas.vinculadas.models import GuiaDeMarcha, GuiaDeMarchaRelacao, GuiaDeMarchaRequisicaoTransporte

PASTA = 'gestao/comando/secr_cmd/gestao/guias_de_marcha/'


def _ano(request, anos):
    ano_atual = timezone.localdate().year
    try:
        return int(request.GET.get('ano') or ano_atual)
    except ValueError:
        return ano_atual


def _modal_apagar(request, titulo, pergunta, action_url, aviso=''):
    html = render_to_string('gestao/em/seclog/modals/_apagar.html', {
        'titulo': titulo, 'pergunta': pergunta, 'aviso': aviso, 'action_url': action_url,
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


# ------------------------------------------------------------------ Requisições de Transporte

@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_requisicoes(request):
    ano_atual = timezone.localdate().year
    anos = sorted({ano_atual} | {d.year for d in GuiaDeMarchaRequisicaoTransporte.objects.exclude(data__isnull=True)
                                .dates('data', 'year')}, reverse=True)
    ano = _ano(request, anos)
    requisicoes = (GuiaDeMarchaRequisicaoTransporte.objects.filter(data__year=ano).select_related('guia')
                   .order_by('-data', '-requisicao_nr_1'))
    return render(request, PASTA + 'requisicoes/index.html', {'requisicoes': requisicoes, 'anos': anos, 'ano': ano})


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_requisicoes_adicionar(request):
    # A partir de uma Guia de Marcha (?guia=pk): pré-preenchida e associada a essa guia; sem guia, fica independente
    guia = None
    if request.GET.get('guia'):
        guia = get_object_or_404(GuiaDeMarcha.objects.select_related('destino__distancia_vap', 'titular'), pk=request.GET['guia'])
        if not guia_tem_requisicao(guia):
            raise Http404('A Guia de Marcha não é por via férrea, rodoviária ou aérea.')
    form = GuiaDeMarchaRequisicaoTransporteForm(request.POST or None, initial=valores_iniciais_da_guia(guia) if guia else None)
    if request.method == 'POST' and form.is_valid():
        requisicao = form.save(commit=False)
        requisicao.criado_por = request.user
        requisicao.guia = guia
        requisicao.save()
        if guia:
            messages.success(request, 'Requisição de Transporte 611{} associada à Guia de Marcha n.º {}.'.format(
                requisicao.numero_formatado, guia.numero_ano))
            return HttpResponseRedirect(reverse('comando_secr_cmd_gestao_guias_de_marcha') + '?ano={}'.format(guia.ano))
        messages.success(request, 'Requisição de Transporte adicionada com sucesso!')
        return HttpResponseRedirect(reverse('comando_secr_cmd_gestao_guias_de_marcha_requisicoes') + '?ano={}'.format(
            requisicao.data.year if requisicao.data else timezone.localdate().year))
    return render(request, PASTA + 'requisicoes/adicionar.html', {
        'form': form, 'guia': guia, 'feriados_anuais': FeriadosGlobal.objects.all(), 'hoje': timezone.localdate(),
        'numero_plus_one': proximo_numero_requisicao(),
    })


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_requisicoes_editar(request, pk):
    requisicao = get_object_or_404(GuiaDeMarchaRequisicaoTransporte, pk=pk)
    form = GuiaDeMarchaRequisicaoTransporteForm(request.POST or None, instance=requisicao)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Requisição de Transporte editada com sucesso!')
        if requisicao.guia_id:
            return HttpResponseRedirect(reverse('comando_secr_cmd_gestao_guias_de_marcha') + '?ano={}'.format(requisicao.guia.ano))
        return HttpResponseRedirect(reverse('comando_secr_cmd_gestao_guias_de_marcha_requisicoes') + '?ano={}'.format(
            requisicao.data.year if requisicao.data else timezone.localdate().year))
    return render(request, PASTA + 'requisicoes/editar.html', {
        'form': form, 'requisicao': requisicao, 'feriados_anuais': FeriadosGlobal.objects.all(), 'hoje': timezone.localdate(),
    })


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_requisicoes_imprimir(request, pk):
    requisicao = get_object_or_404(GuiaDeMarchaRequisicaoTransporte, pk=pk)
    form = GuiaDeMarchaRequisicaoTransporteImprimirForm(request.POST or None, instance=requisicao)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Requisição de Transporte atualizada.')
        return HttpResponseRedirect(reverse('comando_secr_cmd_gestao_guias_de_marcha_requisicoes_imprimir', kwargs={'pk': pk}))
    return render(request, PASTA + 'requisicoes/imprimir.html', {
        'form': form, 'requisicao': requisicao, 'feriados_anuais': FeriadosGlobal.objects.all(), 'hoje': timezone.localdate(),
    })


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_requisicoes_apagar(request, pk):
    requisicao = get_object_or_404(GuiaDeMarchaRequisicaoTransporte, pk=pk)
    if request.method == 'POST':
        requisicao.delete()
        return JsonResponse({'success': True})
    return _modal_apagar(
        request, 'Apagar requisição de transporte',
        'Tem a certeza que pretende apagar a Requisição de Transporte 611{}{}?'.format(
            requisicao.numero_formatado, ' ({})'.format(', '.join(requisicao.utentes)) if requisicao.utentes else ''),
        reverse('comando_secr_cmd_gestao_guias_de_marcha_requisicoes_apagar', kwargs={'pk': pk}))


# ------------------------------------------------------------------ Relações de Guias de Marcha

DESTINOS_URL = {'secpes': GuiaDeMarchaRelacao.DESTINO_SECPES, 'fin': GuiaDeMarchaRelacao.DESTINO_FIN,
                'fin_vp': GuiaDeMarchaRelacao.DESTINO_FIN_VP}


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_relacoes(request):
    ano_atual = timezone.localdate().year
    anos = sorted({ano_atual} | set(GuiaDeMarchaRelacao.objects.values_list('ano', flat=True)), reverse=True)
    ano = _ano(request, anos)
    relacoes = (GuiaDeMarchaRelacao.objects.filter(ano=ano).prefetch_related('guias')
                .annotate(total=Count('guias')).order_by('-numero'))
    por_relacionar = {chave: guias_elegiveis(destino).exclude(pk__in=guias_relacionadas(destino)).count()
                      for chave, destino in DESTINOS_URL.items()}
    return render(request, PASTA + 'relacoes/index.html', {
        'relacoes': relacoes, 'anos': anos, 'ano': ano, 'por_relacionar': por_relacionar,
    })


def _formulario_relacao(request, destino, relacao=None):
    """Lista as guias do destino ainda sem relação (e, ao editar, as desta relação, já marcadas)."""
    disponiveis = guias_elegiveis(destino).exclude(pk__in=guias_relacionadas(destino, excluir_relacao=relacao))
    selecionadas = set(relacao.guias.values_list('pk', flat=True)) if relacao else set()
    if request.method == 'POST':
        ids = [int(i) for i in request.POST.getlist('guias_selecionadas') if str(i).isdigit()]
        validas = list(disponiveis.filter(pk__in=ids))
        if validas:
            with transaction.atomic():
                if relacao is None:
                    relacao = GuiaDeMarchaRelacao(destino=destino, criado_por=request.user)
                    relacao.save()
                relacao.guias.set(validas)
            messages.success(request, 'Relação n.º {} gravada.'.format(relacao.numero_ano))
            return HttpResponseRedirect(reverse('comando_secr_cmd_gestao_guias_de_marcha_relacoes') + '?ano={}'.format(relacao.ano))
        selecionadas = set(ids)
        messages.error(request, 'Selecione pelo menos uma Guia de Marcha.')
    guias = (disponiveis.select_related('destino', 'titular', 'pedido_vp')
             .order_by('-ano', '-numero'))
    return render(request, PASTA + 'relacoes/form.html', {
        'destino': destino, 'relacao': relacao, 'guias': guias, 'selecionadas': selecionadas,
    })


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_relacoes_adicionar(request, destino):
    if destino not in DESTINOS_URL:
        raise Http404()
    return _formulario_relacao(request, DESTINOS_URL[destino])


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_relacoes_editar(request, pk):
    relacao = get_object_or_404(GuiaDeMarchaRelacao, pk=pk)
    return _formulario_relacao(request, relacao.destino, relacao)


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_relacoes_apagar(request, pk):
    relacao = get_object_or_404(GuiaDeMarchaRelacao, pk=pk)
    if request.method == 'POST':
        relacao.delete()
        return JsonResponse({'success': True})
    return _modal_apagar(
        request, 'Apagar relação',
        'Tem a certeza que pretende apagar a Relação de Guias de Marcha n.º {} ({})?'.format(relacao.numero_ano, relacao.destino),
        reverse('comando_secr_cmd_gestao_guias_de_marcha_relacoes_apagar', kwargs={'pk': pk}),
        aviso='As guias desta relação voltam a ficar por relacionar.')


@secretaria
def comando_secr_cmd_gestao_guias_de_marcha_relacoes_imprimir(request, pk):
    relacao = get_object_or_404(GuiaDeMarchaRelacao, pk=pk)
    recebido = {
        GuiaDeMarchaRelacao.DESTINO_SECPES: 'SECÇÃO DE PESSOAL',
        GuiaDeMarchaRelacao.DESTINO_FIN: 'FINANCEIRA/SECLOG',
        GuiaDeMarchaRelacao.DESTINO_FIN_VP: 'FINANCEIRA/SECLOG',
    }[relacao.destino]
    return render(request, PASTA + 'relacoes/imprimir.html', {
        'relacao': relacao, 'guias': relacao.guias.select_related('titular').order_by('ano', 'numero'), 'recebido': recebido,
    })
