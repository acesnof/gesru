"""Dashboard e calendário partilhado do Gabinete de Apoio ao Comandante."""
from functools import wraps
from datetime import datetime, time, timedelta

from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q, Prefetch
from django.db import transaction
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.views.decorators.http import require_http_methods
from django.views.decorators.cache import never_cache

from modulos.gestao.decorators import admin_comando_gac
from modulos.gestao.forms import GACCategoriaEventoForm, GACEventoForm
from modulos.gestao.models import GACCategoriaEvento, GACEvento
from modulos.pessoas.vinculadas.models import PessoaVinculada
from modulos.gestao.services.gac_respostas import resposta_modelo
from modulos.gestao.context_processors import alertas_gac


def _pessoa_json(pessoa):
    return {'id': pessoa.pk, 'nome': pessoa.nim_posto_forma_arma_nome}


def _pessoas_calendario():
    return PessoaVinculada.objects.select_related(
        'user__pessoa_vinculada_identificacao__posto_categoria_civil',
        'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
        'user__pessoa_vinculada_carreira_qualificacao__arma_servico',
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')


def _categoria_json(categoria):
    return {'id': categoria.pk, 'nome': categoria.nome, 'cor': categoria.cor,
            'cerimonia_externa_comandante': categoria.cerimonia_externa_comandante,
            'comandante': _pessoa_json(categoria.comandante) if categoria.comandante else None}


def gac_api(view):
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({'erro': 'A sessão terminou. Inicie sessão novamente.'}, status=401)
        if not admin_comando_gac(request.user):
            return JsonResponse({'erro': 'Não tem acesso ao calendário do gabinete.'}, status=403)
        return view(request, *args, **kwargs)
    return wrapped


def _evento_json(evento):
    inicio, fim = timezone.localtime(evento.inicio), timezone.localtime(evento.fim)
    cor = evento.categoria.cor if evento.categoria else '#64748b'
    passado = evento.fim <= timezone.now()
    return {
        'id': str(evento.pk), 'title': evento.titulo,
        'start': inicio.date().isoformat() if evento.dia_inteiro else inicio.isoformat(),
        'end': fim.date().isoformat() if evento.dia_inteiro else fim.isoformat(),
        'allDay': evento.dia_inteiro, 'backgroundColor': cor, 'borderColor': cor,
        'editable': not evento.cancelado,
        'classNames': (['gac-event-cancelled'] if evento.cancelado else []) + (['gac-event-past'] if passado else []),
        'extendedProps': {
            'passado': passado,
            'descricao': evento.descricao, 'local': evento.local,
            'categoria': evento.categoria_id,
            'categoria_nome': evento.categoria.nome if evento.categoria else 'Sem categoria',
            'cerimonia_externa_comandante': bool(evento.categoria and evento.categoria.cerimonia_externa_comandante),
            'convite_entidade': evento.convite_entidade, 'convite_gesdoc': evento.convite_gesdoc,
            'convite_via_rececao': evento.convite_via_rececao,
            'convite_rececao_observacoes': evento.convite_rececao_observacoes,
            'convite_limite_resposta': evento.convite_limite_resposta.isoformat() if evento.convite_limite_resposta else '',
            'convite_data_envio_resposta': evento.convite_data_envio_resposta.isoformat() if evento.convite_data_envio_resposta else '',
            'guia_marcha_pendente': evento.tem_guia_marcha and not evento.guia_marcha_pedida and not evento.cancelado,
            'convite_decisao': evento.convite_decisao, 'convite_estado': evento.convite_estado,
            'convite_representante': evento.convite_representante,
            **{name: getattr(evento, name) for name, _ in GACEvento.CONVITE_ETAPAS},
            **{name + '_em': getattr(evento, name + '_em').isoformat() if getattr(evento, name + '_em') else ''
               for name, _ in GACEvento.CONVITE_ETAPAS},
            'participantes': [_pessoa_json(p) for p in evento.participantes.all()],
            'participantes_externos': evento.participantes_externos,
            'tem_guia_marcha': evento.tem_guia_marcha,
            'guia_marcha_pedida': evento.guia_marcha_pedida,
            'guia_marcha_data_pedido': evento.guia_marcha_data_pedido.isoformat() if evento.guia_marcha_data_pedido else '',
            'guia_marcha_gesdoc': evento.guia_marcha_gesdoc,
            'observacoes': evento.observacoes, 'cancelado': evento.cancelado,
            'cancelado_em': evento.cancelado_em.isoformat() if evento.cancelado_em else '',
        },
    }


def _prazo_resposta_json(evento, origem):
    cor = origem['borderColor']
    return {
        'id': f'resposta-{evento.pk}', 'title': f'Resposta a: {evento.titulo}',
        'start': evento.convite_limite_resposta.isoformat(),
        'end': (evento.convite_limite_resposta + timedelta(days=1)).isoformat(),
        'allDay': True, 'editable': False,
        'backgroundColor': 'transparent', 'borderColor': cor, 'textColor': cor,
        'classNames': ['gac-response-deadline'],
        'extendedProps': {**origem['extendedProps'], 'tipo': 'prazo_resposta', 'evento_origem': origem},
    }


@login_required(login_url='/login/')
@user_passes_test(admin_comando_gac, login_url='/acesso_negado/')
def comando_gac_dashboard(request):
    evento_inicial = None
    pk = request.GET.get('evento', '')
    if pk.isdigit():
        evento = GACEvento.objects.select_related('categoria').prefetch_related(
            Prefetch('participantes', queryset=_pessoas_calendario())).filter(pk=pk).first()
        if evento:
            evento_inicial = _evento_json(evento)
    pessoas = _pessoas_calendario().filter(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual='Ativo',
        conta_administrativa=False)
    return render(request, 'gestao/comando/gabinete_apoio_comandante/dashboard.html',
                  {'gac_pessoas': [_pessoa_json(p) for p in pessoas], 'gac_evento_inicial': evento_inicial})


@gac_api
@require_http_methods(['GET'])
@never_cache
def comando_gac_alertas(request):
    contexto = alertas_gac(request)
    html = render_to_string('gestao/comando/gabinete_apoio_comandante/includes/alertas_cabecalho.html', contexto)
    return JsonResponse({'html': html, 'total': contexto['gac_alertas']['total']})


@gac_api
@require_http_methods(['GET', 'POST'])
def comando_gac_eventos(request):
    if request.method == 'POST':
        instance = None
        if request.POST.get('acao') == 'resposta_modelo' and request.POST.get('id'):
            if not request.POST['id'].isdigit():
                return JsonResponse({'erro': 'Evento inválido.'}, status=400)
            instance = get_object_or_404(GACEvento, pk=request.POST['id'])
        form = GACEventoForm(request.POST, instance=instance)
        if not form.is_valid():
            return JsonResponse({'erros': form.errors}, status=400)
        if request.POST.get('acao') == 'resposta_modelo':
            try:
                texto = resposta_modelo(form.instance, form.cleaned_data['participantes'],
                                       form.cleaned_data['participantes_externos'])
            except ValidationError as error:
                return JsonResponse({'erro': ' '.join(error.messages)}, status=400)
            return JsonResponse({'texto': texto})
        evento = form.save(commit=False)
        evento.criado_por = request.user
        with transaction.atomic():
            evento.save()
            form.save_m2m()
        return JsonResponse(_evento_json(evento), status=201)
    try:
        inicio = parse_datetime(request.GET.get('start', ''))
        fim = parse_datetime(request.GET.get('end', ''))
        if not inicio or not fim:
            raise ValueError
        if timezone.is_naive(inicio):
            inicio = timezone.make_aware(inicio)
        if timezone.is_naive(fim):
            fim = timezone.make_aware(fim)
        if fim <= inicio:
            raise ValueError
    except (ValueError, TypeError):
        return JsonResponse({'erro': 'Indique um intervalo válido para o calendário.'}, status=400)
    eventos = GACEvento.objects.select_related('categoria').prefetch_related(
        Prefetch('participantes', queryset=_pessoas_calendario())
    ).filter(Q(inicio__lt=fim, fim__gt=inicio) | Q(
        categoria__cerimonia_externa_comandante=True, cancelado=False, convite_entidade_respondida=False,
        convite_limite_resposta__gte=timezone.localtime(inicio).date(),
        convite_limite_resposta__lte=timezone.localtime(fim).date()))
    pesquisa = request.GET.get('q', '').strip()[:180]
    if pesquisa:
        eventos = eventos.filter(Q(titulo__icontains=pesquisa) | Q(local__icontains=pesquisa) |
                                 Q(descricao__icontains=pesquisa))
    result = []
    for evento in eventos:
        origem = _evento_json(evento)
        if evento.inicio < fim and evento.fim > inicio:
            result.append(origem)
        if (evento.categoria and evento.categoria.cerimonia_externa_comandante
                and not evento.cancelado and not evento.convite_entidade_respondida and evento.convite_limite_resposta):
            prazo = timezone.make_aware(datetime.combine(evento.convite_limite_resposta, time.min))
            prazo_fim = timezone.make_aware(datetime.combine(evento.convite_limite_resposta + timedelta(days=1), time.min))
            if prazo < fim and prazo_fim > inicio:
                result.append(_prazo_resposta_json(evento, origem))
    return JsonResponse(result, safe=False)


@gac_api
@require_http_methods(['POST'])
def comando_gac_evento(request, pk):
    evento = get_object_or_404(GACEvento.objects.select_related('categoria'), pk=pk)
    if request.POST.get('acao') == 'apagar':
        evento.delete()
        return JsonResponse({'ok': True})
    if request.POST.get('acao') in ('cancelar', 'reativar'):
        evento.cancelado = request.POST.get('acao') != 'reativar'
        if evento.cancelado and evento.cancelado_em is None:
            evento.cancelado_em = timezone.now()
        elif not evento.cancelado:
            evento.cancelado_em = None
        evento.save(update_fields=['cancelado', 'cancelado_em', 'atualizado_em'])
        return JsonResponse(_evento_json(evento))
    if request.POST.get('acao') == 'reagendar':
        if evento.cancelado:
            return JsonResponse({'erro': 'Reative o evento antes de o reagendar.'}, status=400)
        # Um arrastamento altera apenas datas; preserva participantes e detalhes.
        data = {name: getattr(evento, name) for name in GACEventoForm.Meta.fields if name != 'participantes'}
        data['participantes'] = list(evento.participantes.values_list('pk', flat=True))
        data.update({name: request.POST.get(name, '') for name in ('inicio', 'fim', 'dia_inteiro')})
    else:
        data = request.POST
    form = GACEventoForm(data, instance=evento)
    if not form.is_valid():
        return JsonResponse({'erros': form.errors}, status=400)
    with transaction.atomic():
        evento = form.save()
    return JsonResponse(_evento_json(evento))


@gac_api
@require_http_methods(['GET', 'POST'])
def comando_gac_categorias(request):
    if request.method == 'GET':
        return JsonResponse([_categoria_json(c) for c in GACCategoriaEvento.objects.select_related('comandante__user')], safe=False)
    pk = request.POST.get('id')
    if pk and not pk.isdigit():
        return JsonResponse({'erro': 'Categoria inválida.'}, status=400)
    categoria = get_object_or_404(GACCategoriaEvento, pk=pk) if pk else None
    if request.POST.get('acao') == 'apagar':
        if categoria is None:
            return JsonResponse({'erro': 'Selecione uma categoria.'}, status=400)
        categoria.delete()
        return JsonResponse({'ok': True})
    form = GACCategoriaEventoForm(request.POST, instance=categoria)
    if not form.is_valid():
        return JsonResponse({'erros': form.errors}, status=400)
    categoria = form.save()
    return JsonResponse(_categoria_json(categoria))
