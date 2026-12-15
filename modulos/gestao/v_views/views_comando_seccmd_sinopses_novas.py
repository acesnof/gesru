"""Secretaria de Comando — Sinopses (novo sistema, independente das sinopses antigas)."""
import json

from django.contrib import messages
from django.db.models import Q
from django.http import Http404, HttpResponseRedirect, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone

from modulos.gestao.sinopses import SinopseForm, descricao_guia_externa, descricao_guia_interna, guias_candidatas
from modulos.gestao.v_views.views_comando_seccmd_guias_de_marcha import secretaria
from modulos.pessoas.vinculadas.models import Sinopse
from modulos.qop.models import QOPCargoPostoPessoal

PASTA = 'gestao/comando/secr_cmd/gestao/sinopses_novas/'
TIPOS_URL = {'internas': Sinopse.TIPO_INTERNAS, 'externas': Sinopse.TIPO_EXTERNAS, 'manual': Sinopse.TIPO_MANUAL}
TITULOS = {Sinopse.TIPO_INTERNAS: 'Sinopse — Guias de Marcha Internas', Sinopse.TIPO_EXTERNAS: 'Sinopse — Guias de Marcha Externas',
           Sinopse.TIPO_MANUAL: 'Sinopse Manual'}

_SELECT_GUIAS_INTERNAS = 'guias_internas__titular__user__pessoa_vinculada_identificacao__posto_categoria_civil'


def _linhas(sinopse):
    """Linhas da tabela/impressão: (quantidade, descrição, observações) — guias ou itens manuais."""
    if sinopse.tipo == Sinopse.TIPO_MANUAL:
        return [(i.quantidade, i.descricao, i.observacoes) for i in sinopse.itens.all()]
    return []


def _descricoes_guias(sinopse):
    if sinopse.tipo == Sinopse.TIPO_INTERNAS:
        return [descricao_guia_interna(g) for g in sinopse.guias_internas.all()]
    if sinopse.tipo == Sinopse.TIPO_EXTERNAS:
        return [descricao_guia_externa(g) for g in sinopse.guias_externas.all()]
    return []


@secretaria
def comando_secr_cmd_gestao_sinopses_novas(request):
    ano_atual = timezone.localdate().year
    anos = sorted({ano_atual} | set(Sinopse.objects.values_list('ano', flat=True)), reverse=True)
    try:
        ano = int(request.GET.get('ano') or ano_atual)
    except ValueError:
        ano = ano_atual
    sinopses = list(Sinopse.objects.filter(ano=ano).select_related('destino')
                    .prefetch_related(_SELECT_GUIAS_INTERNAS, 'guias_externas', 'itens').order_by('-numero'))
    for s in sinopses:
        s.descricoes = _descricoes_guias(s) or ['{}{}'.format('{} × '.format(i.quantidade) if i.quantidade else '', i.descricao)
                                               for i in s.itens.all()]
    return render(request, PASTA + 'index.html', {'sinopses': sinopses, 'anos': anos, 'ano': ano})


def _formulario(request, tipo, sinopse=None):
    form = SinopseForm(request.POST or None, instance=sinopse, tipo=tipo)
    if request.method == 'POST' and form.is_valid():
        sinopse = form.save(criado_por=request.user)
        if form.numero_pedido != sinopse.numero:
            messages.warning(request, 'O n.º {:02d}/{} já estava atribuído: a sinopse ficou com o n.º {}.'.format(
                form.numero_pedido, sinopse.ano, sinopse.numero_ano))
        messages.success(request, 'Sinopse n.º {} gravada.'.format(sinopse.numero_ano))
        return HttpResponseRedirect(reverse('comando_secr_cmd_gestao_sinopses_novas') + '?ano={}'.format(sinopse.ano))
    return render(request, PASTA + 'form.html', {
        'form': form, 'sinopse': sinopse, 'tipo': tipo, 'titulo': TITULOS[tipo], 'manual': tipo == Sinopse.TIPO_MANUAL,
        'maximo_itens': Sinopse.MAXIMO_ITENS,
        'moradas': json.dumps({str(d.pk): d.morada_completa() or '' for d in form.fields['destino'].queryset}),
    })


@secretaria
def comando_secr_cmd_gestao_sinopses_novas_adicionar(request, tipo):
    if tipo not in TIPOS_URL:
        raise Http404()
    return _formulario(request, TIPOS_URL[tipo])


@secretaria
def comando_secr_cmd_gestao_sinopses_novas_editar(request, pk):
    sinopse = get_object_or_404(Sinopse, pk=pk)
    return _formulario(request, sinopse.tipo, sinopse)


@secretaria
def comando_secr_cmd_gestao_sinopses_novas_guias(request):
    """JSON: guias do destino escolhido (ano atual, ou todas com ?todas=1)."""
    tipo = request.GET.get('tipo')
    destino = request.GET.get('destino')
    if tipo not in (Sinopse.TIPO_INTERNAS, Sinopse.TIPO_EXTERNAS) or not str(destino).isdigit():
        return JsonResponse({'guias': []})
    return JsonResponse({'guias': guias_candidatas(tipo, int(destino), todas=request.GET.get('todas') == '1')})


@secretaria
def comando_secr_cmd_gestao_sinopses_novas_apagar(request, pk):
    sinopse = get_object_or_404(Sinopse, pk=pk)
    if request.method == 'POST':
        sinopse.delete()
        return JsonResponse({'success': True})
    html = render_to_string('gestao/em/seclog/modals/_apagar.html', {
        'titulo': 'Apagar sinopse',
        'pergunta': 'Tem a certeza que pretende apagar a Sinopse n.º {} ({})?'.format(sinopse.numero_ano, sinopse.destino_nome),
        'action_url': reverse('comando_secr_cmd_gestao_sinopses_novas_apagar', kwargs={'pk': pk}),
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


@secretaria
def comando_secr_cmd_gestao_sinopses_novas_imprimir(request, pk):
    sinopse = get_object_or_404(Sinopse.objects.select_related('destino').prefetch_related(_SELECT_GUIAS_INTERNAS, 'guias_externas', 'itens'), pk=pk)
    # Quem expede: militares da Secretaria de Comando no QOP (como nas sinopses antigas)
    qop = (QOPCargoPostoPessoal.objects.filter(Q(qop__nome='REGIMENTO DE TRANSMISSÕES') & Q(numero_ordem__in=[5, 6, 8, 9]))
           .select_related('pessoa_vinculada__user__pessoa_vinculada_identificacao')
           .order_by('numero_ordem', 'pessoa_vinculada__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa'))
    expedidores = []
    for c in qop:
        p = c.pessoa_vinculada
        if p and p.nome_apelido_em_uso():
            try:
                posto = p.user.pessoa_vinculada_identificacao.posto_abreviatura
            except Exception:
                posto = ''
            item = {'nome': p.nome_apelido_em_uso().title(), 'posto': posto}
            if item not in expedidores:
                expedidores.append(item)
    guias = _descricoes_guias(sinopse)
    return render(request, PASTA + 'imprimir.html', {
        'sinopse': sinopse, 'guias': guias, 'itens': _linhas(sinopse), 'expedidores': expedidores,
        'copias': ['ORIGINAL', 'DUPLICADO'],
        'postos': list(dict.fromkeys(e['posto'] for e in expedidores if e['posto'])),
    })
