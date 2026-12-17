"""Gastos Mensais da Unidade: contagens, registo e visualização (Impressões, Água, Gás e Eletricidade).

Fluxo:
1. Quem é responsável regista as contagens:
   - Impressões: grupo «CCS Secção de Comunicações e Sistemas de Informação» (tabela mensal);
   - Água, Gás e Eletricidade: quem está escalado numa Escala de Serviço com «Efetua registo/contagens (água/gás/luz)»
     (calendário do mês; clicar no dia abre o modal das contagens).
2. A Secção Logística verifica (e pode editar) os registos em «Contagens/Registos» e gere os contadores e os depósitos.
3. Só os registos verificados entram na visualização (gráficos) dos Gastos Mensais.

Os modais usam o modal AJAX comum (static/gestao/js/secform.js, botões data-sf-modal): as views devolvem
{success: False, html} para mostrar o modal e {success: True} para recarregar a página.
"""
import calendar
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation

from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.db.models import Count, Max, Min
from django.http import Http404, HttpResponseRedirect, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone

from modulos.administracao.models import FeriadosGlobal
from modulos.unidade.decorators import gastos_pode_consumos, gastos_pode_impressoes, gastos_pode_validar
from modulos.unidade.forms import (
    GastosContadorForm, GastosContagemSecLogForm, GastosGasDepositoForm, GastosGasMovimentoSecLogForm,
    GastosImpressaoForm, GastosImpressaoSecLogForm, GastosLimitesImpressaoForm,
)
from modulos.unidade.models import (
    GastosContador, GastosContagem, GastosGasDeposito, GastosGasMovimento, GastosLimitesImpressao, GastosMensaisImpressao,
)

TEMPLATES = 'unidade/passar/gastos_mensais/'

AREAS = {
    'impressoes': {'chave': 'impressoes', 'titulo': 'Impressões', 'icone': 'ti-printer', 'unidade': 'impressões'},
    'agua': {'chave': 'agua', 'titulo': 'Água', 'icone': 'ti-droplet', 'unidade': 'm³', 'tipo': GastosContador.AGUA},
    'gas': {'chave': 'gas', 'titulo': 'Gás', 'icone': 'ti-flame', 'unidade': 'L'},
    'luz': {'chave': 'luz', 'titulo': 'Eletricidade', 'icone': 'ti-bolt', 'unidade': 'kWh', 'tipo': GastosContador.LUZ},
}
AREAS_CALENDARIO = ('agua', 'gas', 'luz')
MESES = ('Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez')
MESES_EXTENSO = ('Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho', 'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro')


# ---------------------------------------------------------------- utilitários

def _requer(teste):
    def decorador(view):
        return login_required(login_url='/login/')(user_passes_test(teste, login_url='/acesso_negado/')(view))
    return decorador


def _ajax(request):
    return request.headers.get('x-requested-with') == 'XMLHttpRequest'


def _modal(request, template, contexto):
    return JsonResponse({'success': False, 'html': render_to_string(TEMPLATES + 'modals/' + template, contexto, request=request)})


def _modal_confirmar(request, titulo, pergunta, action='', detalhes=None, aviso='', bloquear=False, botao='apagar'):
    """Modal só com texto (apagar, verificar, desativar). `bloquear` mostra apenas «Fechar»."""
    return _modal(request, 'confirmar.html', {
        'titulo': titulo, 'pergunta': pergunta, 'action': action, 'detalhes': detalhes or [],
        'aviso': aviso, 'bloquear': bloquear, 'botao': botao,
    })


def _area(area, permitidas=tuple(AREAS)):
    if area not in permitidas:
        raise Http404
    return AREAS[area]


def quem(user):
    """«SAj Tm FILIPE FONSECA» (ou o NIM, se a pessoa não estiver vinculada)."""
    if user is None:
        return ''
    pessoa = getattr(user, 'pessoa_vinculada', None)
    try:
        return pessoa.posto_forma_arma_primeiro_e_ultimo_nome or user.username
    except Exception:
        return user.username


def _rotulo_mes(ano, mes):
    return f'{MESES[mes - 1]}/{str(ano)[-2:]}'


def _mes_seguinte(ano, mes, passo=1):
    total = ano * 12 + (mes - 1) + passo
    return total // 12, total % 12 + 1


def _ler_mes(texto, padrao):
    try:
        ano, mes = (int(p) for p in (texto or '').split('-')[:2])
        if 2000 <= ano <= 2100 and 1 <= mes <= 12:
            return ano, mes
    except ValueError:
        pass
    return padrao


def _numero(valor):
    if valor is None:
        return None
    valor = float(valor)
    return int(valor) if valor.is_integer() else round(valor, 2)


def _pessoas(*registos):
    """Pré-carrega as pessoas (registou/alterou/verificou) para mostrar os nomes sem consultas repetidas."""
    from django.contrib.auth.models import User
    ids = {getattr(r, campo) for r in registos for campo in ('registado_por_id', 'alterado_por_id', 'verificado_por_id') if getattr(r, campo)}
    utilizadores = User.objects.filter(pk__in=ids).select_related(
        'pessoa_vinculada', 'pessoa_vinculada_identificacao__posto_categoria_civil',
        'pessoa_vinculada_identificacao__forma_prestacao_servico', 'pessoa_vinculada_identificacao__situacao_geral',
        'pessoa_vinculada_carreira_qualificacao__arma_servico',
    )
    nomes = {u.pk: quem(u) for u in utilizadores}
    for r in registos:
        r.nome_registado_por = nomes.get(r.registado_por_id, '')
        r.nome_alterado_por = nomes.get(r.alterado_por_id, '')
        r.nome_verificado_por = nomes.get(r.verificado_por_id, '')
    return registos


def _dias_reduzidos(desde, ate):
    """Dias de atividade reduzida no intervalo: fins de semana e feriados (FeriadosGlobal)."""
    from modulos.administracao.models import FeriadosGlobal
    feriados = set(FeriadosGlobal.objects.filter(data__range=(desde, ate)).values_list('data', flat=True))
    return lambda dia: dia.weekday() >= 5 or dia in feriados


def analise_agua(desde, ate, contador_ids=None):
    """Análise das contagens de água, por (contador, dia) com contagens nesse dia e no anterior.

    - gasto_24h: 1.ª contagem do dia − 1.ª contagem do dia anterior (= gasto do dia anterior);
    - gasto_noite: 1.ª contagem do dia − última contagem do dia anterior (ex.: 23h/06h);
    - alerta_24h: gasto_24h acima do limite diário do contador;
    - alerta_noite: gasto_noite acima do limite noturno do contador;
    - alerta: qualquer um dos dois.
    Os limites (normal/reduzido) são os do dia anterior, que é o dia a que corresponde o gasto (o gasto de
    domingo mede-se na 1.ª contagem de segunda; a noite de domingo para segunda conta como domingo).
    Devolve {(contador_id, dia): {...}}; 'pk' é a 1.ª contagem do dia (a linha onde se mostra a análise).
    """
    qs = GastosContagem.objects.filter(contador__tipo=GastosContador.AGUA, data__range=(desde - timedelta(days=1), ate))
    if contador_ids is not None:
        qs = qs.filter(contador_id__in=contador_ids)
    por_dia = defaultdict(list)
    for pk, contador_id, dia, leitura in qs.order_by('contador_id', 'data', 'hora').values_list('pk', 'contador_id', 'data', 'leitura'):
        por_dia[(contador_id, dia)].append((pk, leitura))
    limites = {c.pk: ((c.limite_normal, c.limite_reduzido), (c.limite_noite_normal, c.limite_noite_reduzido))
               for c in GastosContador.objects.filter(pk__in={c for c, _ in por_dia}).only(
                   'limite_normal', 'limite_reduzido', 'limite_noite_normal', 'limite_noite_reduzido')}
    reduzido = _dias_reduzidos(desde - timedelta(days=1), ate)
    analise = {}
    for (contador_id, dia), leituras in por_dia.items():
        ontem = dia - timedelta(days=1)
        anteriores = por_dia.get((contador_id, ontem))
        if dia < desde or not anteriores:
            continue
        primeira = leituras[0][1]
        dia_reduzido = reduzido(ontem)
        limite = limites[contador_id][0][1 if dia_reduzido else 0]
        limite_noite = limites[contador_id][1][1 if dia_reduzido else 0]
        gasto_24h = primeira - anteriores[0][1]
        gasto_noite = primeira - anteriores[-1][1]
        alerta_24h = limite is not None and gasto_24h > limite
        # só há período noturno com mais de uma contagem no dia anterior
        alerta_noite = limite_noite is not None and len(anteriores) > 1 and gasto_noite > limite_noite
        analise[(contador_id, dia)] = {
            'pk': leituras[0][0],
            'gasto_24h': gasto_24h,
            'gasto_noite': gasto_noite,
            'limite': limite,
            'limite_noite': limite_noite,
            'reduzido': dia_reduzido,
            'alerta_24h': alerta_24h,
            'alerta_noite': alerta_noite,
            'alerta': alerta_24h or alerta_noite,
        }
    return analise


def _hora_curta(hora):
    """'06:00' → '06h'; '23:30' → '23h30'."""
    return hora[:2] + 'h' + ('' if hora.endswith(':00') else hora[3:5])


def rotulo_gasto_noite(contadores):
    """Cabeçalho da coluna do gasto noturno, ex.: «Gasto 23h/06h» (genérico se os contadores tiverem horas diferentes)."""
    pares = {(c.horas_ordenadas[-1], c.horas_ordenadas[0]) for c in contadores if len(c.horas_ordenadas) > 1}
    if len(pares) == 1:
        ultima, primeira = pares.pop()
        return f'Gasto {_hora_curta(ultima)}/{_hora_curta(primeira)}'
    return 'Gasto noturno'


def contagens_negativas(tipo, desde, ate, contador_ids=None):
    """Contagens (água/eletricidade) com gasto negativo: leitura inferior à leitura anterior do mesmo contador.
    Pode indicar uma contagem mal feita; deixa-se gravar, mas fica assinalada. Devolve {pk: (diferença, data)}."""
    qs = GastosContagem.objects.filter(contador__tipo=tipo, data__range=(desde - timedelta(days=400), ate))
    if contador_ids is not None:
        qs = qs.filter(contador_id__in=contador_ids)
    negativas, anterior = {}, {}
    for pk, contador_id, dia, leitura in qs.order_by('contador_id', 'data', 'hora').values_list('pk', 'contador_id', 'data', 'leitura'):
        if dia >= desde and contador_id in anterior and leitura < anterior[contador_id]:
            negativas[pk] = (leitura - anterior[contador_id], dia)
        anterior[contador_id] = leitura
    return negativas


def _negativas_pendentes(tipo):
    """N.º de contagens por verificar com gasto negativo (saem do sininho quando a SecLog verifica)."""
    pendentes = GastosContagem.objects.filter(verificado_em__isnull=True, contador__tipo=tipo)
    intervalo = pendentes.aggregate(desde=Min('data'), ate=Max('data'))
    if not intervalo['desde']:
        return 0
    ids = set(pendentes.values_list('pk', flat=True))
    return sum(1 for pk in contagens_negativas(tipo, intervalo['desde'], intervalo['ate']) if pk in ids)


def _alertas_agua_pendentes():
    """N.º de alertas de água em contagens ainda por verificar (deixam o sininho quando a SecLog verifica)."""
    pendentes = GastosContagem.objects.filter(verificado_em__isnull=True, contador__tipo=GastosContador.AGUA)
    intervalo = pendentes.aggregate(desde=Min('data'), ate=Max('data'))
    if not intervalo['desde']:
        return 0
    ids = set(pendentes.values_list('pk', flat=True))
    analise = analise_agua(intervalo['desde'], intervalo['ate'])
    return sum(1 for a in analise.values() if a['alerta'] and a['pk'] in ids)


def gastos_contagens_pendentes():
    """Registos por verificar pela Secção Logística, por área (usado também no sininho do cabeçalho)."""
    pendentes = {
        'impressoes': GastosMensaisImpressao.objects.filter(verificado_em__isnull=True).count(),
        'agua': GastosContagem.objects.filter(verificado_em__isnull=True, contador__tipo=GastosContador.AGUA).count(),
        'gas': GastosGasMovimento.objects.filter(verificado_em__isnull=True).count(),
        'luz': GastosContagem.objects.filter(verificado_em__isnull=True, contador__tipo=GastosContador.LUZ).count(),
    }
    pendentes['total'] = sum(pendentes.values())
    pendentes['alertas_agua'] = _alertas_agua_pendentes() if pendentes['agua'] else 0
    pendentes['negativos_agua'] = _negativas_pendentes(GastosContador.AGUA) if pendentes['agua'] else 0
    pendentes['negativos_luz'] = _negativas_pendentes(GastosContador.LUZ) if pendentes['luz'] else 0
    pendentes['negativos'] = pendentes['negativos_agua'] + pendentes['negativos_luz']
    return pendentes


# ---------------------------------------------------------------- visualização (só registos verificados)

LIMITE_DIARIO = 62  # períodos até 62 dias: gráfico dia a dia; acima: mês a mês


def _ler_data(texto):
    try:
        return datetime.strptime((texto or '').strip(), '%Y-%m-%d').date()
    except ValueError:
        return None


def _periodo(inicio=None, fim=None):
    """Período do gráfico; por defeito, o mês atual (do dia 1 ao último dia)."""
    hoje = timezone.localdate()
    if not inicio or not fim:
        return hoje.replace(day=1), hoje.replace(day=calendar.monthrange(hoje.year, hoje.month)[1])
    if inicio > fim:
        inicio, fim = fim, inicio
    return max(inicio, fim - timedelta(days=366 * 10)), fim  # no máximo 10 anos


def _meses_entre(inicio, fim):
    meses, atual = [], (inicio.year, inicio.month)
    while atual <= (fim.year, fim.month):
        meses.append(atual)
        atual = _mes_seguinte(*atual)
    return meses


def _intervalos(inicio, fim, so_mensal=False):
    """(diário?, chaves, rótulos) dos pontos do gráfico."""
    if not so_mensal and (fim - inicio).days < LIMITE_DIARIO:
        dias = [inicio + timedelta(days=i) for i in range((fim - inicio).days + 1)]
        return True, dias, [d.strftime('%d/%m') for d in dias]
    meses = _meses_entre(inicio, fim)
    return False, meses, [_rotulo_mes(*m) for m in meses]


def _chave(dia, diario):
    return dia if diario else (dia.year, dia.month)


def _serie(valores, chaves):
    return [_numero(valores[k]) if k in valores else None for k in chaves]


def _resumo(area, diario, rotulos, series, principal=0, empilhado=False, extra=None, secundaria=None):
    valores = series[principal]['data']
    com_dados = [(i, v) for i, v in enumerate(valores) if v is not None]
    total = sum(v for _, v in com_dados)
    ultimo = com_dados[-1] if com_dados else None
    anterior = com_dados[-2] if len(com_dados) > 1 else None
    return {
        **AREAS[area],
        'diario': diario,
        'categorias': rotulos,
        'series': series,
        'principal': series[principal]['name'],
        'empilhado': empilhado,
        'total': _numero(total),
        'media': _numero(total / len(com_dados)) if com_dados else 0,
        'ultimo': ultimo[1] if ultimo else None,
        'ultimo_rotulo': rotulos[ultimo[0]] if ultimo else '',
        'variacao': _numero(ultimo[1] - anterior[1]) if ultimo and anterior else None,
        # sem dados só quando nenhuma série tem valores (ex.: no gás pode haver só entradas)
        'sem_dados': not any(v is not None for s in series for v in s['data']),
        'extra': extra or [],
        'secundaria': ({'nome': series[secundaria]['name'], 'total': _numero(sum(v for v in series[secundaria]['data'] if v is not None))}
                       if secundaria is not None else None),
    }


def _grafico_impressoes(inicio, fim):
    """Impressões: registo mensal, por isso os pontos são sempre meses."""
    diario, chaves, rotulos = _intervalos(inicio, fim, so_mensal=True)
    pb, cores, total = {}, {}, {}
    for r in GastosMensaisImpressao.objects.filter(verificado_em__isnull=False, data__gte=inicio.replace(day=1),
                                                   data__lte=fim.replace(day=calendar.monthrange(fim.year, fim.month)[1])):
        k = (r.data.year, r.data.month)
        pb[k] = pb.get(k, 0) + (r.pb or 0)
        cores[k] = cores.get(k, 0) + (r.cores or 0)
        total[k] = pb[k] + cores[k]
    series = [
        {'name': 'Total', 'data': _serie(total, chaves), 'oculta': True},
        {'name': 'Preto/Branco', 'data': _serie(pb, chaves), 'cor': '#5d6d7e'},
        {'name': 'Cores', 'data': _serie(cores, chaves), 'cor': '#2eb395'},
    ]
    limites = GastosLimitesImpressao.atual()
    linhas = [{'nome': f'Limite {nome}', 'valor': valor, 'cor': cor}
              for nome, valor, cor in (('P/B', limites.limite_pb, '#5d6d7e'), ('Cores', limites.limite_cores, '#2eb395'))
              if valor is not None]
    # com limites, as barras ficam lado a lado (empilhadas não se comparavam com a linha de cada tipo)
    resumo = _resumo('impressoes', diario, rotulos, series, empilhado=not linhas)
    resumo['limites'] = linhas
    return resumo


def _grafico_contadores(area, inicio, fim):
    """Água/Eletricidade: consumo = diferença entre leituras verificadas seguidas do mesmo contador,
    contada no dia (ou mês) da leitura mais recente; diferenças negativas (contador trocado) são ignoradas."""
    diario, chaves, rotulos = _intervalos(inicio, fim)
    consumo, anterior = defaultdict(Decimal), {}
    leituras = (GastosContagem.objects
                .filter(contador__tipo=AREAS[area]['tipo'], verificado_em__isnull=False, data__range=(inicio - timedelta(days=366), fim))
                .order_by('contador_id', 'data', 'hora').values_list('contador_id', 'data', 'leitura'))
    for contador_id, dia, leitura in leituras:
        if dia >= inicio and contador_id in anterior and leitura >= anterior[contador_id]:
            consumo[_chave(dia, diario)] += leitura - anterior[contador_id]
        anterior[contador_id] = leitura
    series = [{'name': 'Consumo', 'data': _serie(consumo, chaves)}]
    resumo = _resumo(area, diario, rotulos, series)
    if area == 'agua' and diario:
        # limites 24h (soma dos contadores ativos): uma linha para os dias normais e outra para os de atividade reduzida
        limites = GastosContador.objects.filter(tipo=GastosContador.AGUA, ativo=True).values_list('limite_normal', 'limite_reduzido')
        linhas = []
        for nome, indice, cor in (('Limite 24h normal', 0, '#ed5565'), ('Limite 24h reduzida', 1, '#f8ac59')):
            valores = [l[indice] for l in limites if l[indice] is not None]
            if valores:
                linhas.append({'nome': nome, 'valor': _numero(sum(valores)), 'cor': cor})
        resumo['limites'] = linhas
    return resumo


def _grafico_gas(inicio, fim):
    diario, chaves, rotulos = _intervalos(inicio, fim)
    entradas, saidas = defaultdict(Decimal), defaultdict(Decimal)
    for m in GastosGasMovimento.objects.filter(verificado_em__isnull=False, data__range=(inicio, fim)):
        (entradas if m.tipo == GastosGasMovimento.ENTRADA else saidas)[_chave(m.data, diario)] += m.valor
    existencias = {}
    for m in GastosGasMovimento.objects.filter(verificado_em__isnull=False, data__lte=fim).order_by('data', 'pk'):
        existencias[m.deposito_id] = m.existencia
    series = [
        {'name': 'Saídas', 'data': _serie(saidas, chaves), 'cor': '#ed5565'},
        {'name': 'Entradas', 'data': _serie(entradas, chaves), 'cor': '#2eb395'},
    ]
    extra = [(f'Existência em {fim.strftime("%d/%m/%Y")}', _numero(sum(existencias.values())))] if existencias else []
    total_entradas = _numero(sum(entradas.values()))
    extra = [('Entradas no período', total_entradas)] + extra
    return _resumo('gas', diario, rotulos, series, extra=extra, secundaria=1)


def _dias_nao_uteis(inicio, fim):
    """Rótulos (dd/mm) dos fins de semana e feriados do período, para os destacar no gráfico diário."""
    feriados = set(FeriadosGlobal.objects.filter(data__range=(inicio, fim)).values_list('data', flat=True))
    dias = (inicio + timedelta(days=i) for i in range((fim - inicio).days + 1))
    return [d.strftime('%d/%m') for d in dias if d.weekday() >= 5 or d in feriados]


MESES_IMPRESSOES = 6  # impressões: por defeito, os últimos 6 meses (registo mensal; o mês atual sozinho diz pouco)


def _periodo_impressoes(inicio, fim, por_defeito):
    """Período do gráfico das impressões: o escolhido ou, por defeito, os últimos MESES_IMPRESSOES meses (incluindo o atual)."""
    if not por_defeito:
        return inicio, fim
    ano, mes = fim.year, fim.month - (MESES_IMPRESSOES - 1)
    while mes < 1:
        ano, mes = ano - 1, mes + 12
    return date(ano, mes, 1), fim


def _graficos(inicio, fim, por_defeito=False):
    inicio_imp, fim_imp = _periodo_impressoes(inicio, fim, por_defeito)
    impressoes = _grafico_impressoes(inicio_imp, fim_imp)
    if por_defeito:
        impressoes['periodo_texto'] = f'{inicio_imp.strftime("%d/%m/%Y")} a {fim_imp.strftime("%d/%m/%Y")}'
    return {
        'periodo': {'inicio': inicio.isoformat(), 'fim': fim.isoformat(),
                    'texto': f'{inicio.strftime("%d/%m/%Y")} a {fim.strftime("%d/%m/%Y")}',
                    'nao_uteis': _dias_nao_uteis(inicio, fim) if (fim - inicio).days < LIMITE_DIARIO else []},
        'areas': {
            'impressoes': impressoes,
            'agua': _grafico_contadores('agua', inicio, fim),
            'gas': _grafico_gas(inicio, fim),
            'luz': _grafico_contadores('luz', inicio, fim),
        },
    }


@login_required(login_url='/login/')
def unidade_passar_gastos(request):
    """Visualização dos gastos (só registos verificados pela SecLog) e acessos ao registo, conforme as permissões.
    Por defeito o gráfico mostra o mês atual; o período escolhido é pedido a unidade_passar_gastos_dados."""
    graficos = _graficos(*_periodo(), por_defeito=True)
    pode_validar = gastos_pode_validar(request.user)
    return render(request, TEMPLATES + 'index.html', {
        'graficos': graficos,
        'gastos_lista': list(graficos['areas'].values()),
        'pode_impressoes': gastos_pode_impressoes(request.user),
        'pode_consumos': gastos_pode_consumos(request.user),
        'pode_validar': pode_validar,
        'pendentes': gastos_contagens_pendentes() if pode_validar else None,
    })


@login_required(login_url='/login/')
def unidade_passar_gastos_dados(request):
    """Dados dos gráficos para o período escolhido (?inicio=AAAA-MM-DD&fim=AAAA-MM-DD)."""
    inicio, fim = _ler_data(request.GET.get('inicio')), _ler_data(request.GET.get('fim'))
    return JsonResponse(_graficos(*_periodo(inicio, fim), por_defeito=not (inicio and fim)))


# ---------------------------------------------------------------- registo: impressões (CCS SCSI)

@_requer(gastos_pode_impressoes)
def unidade_gastos_impressoes(request):
    registos = _pessoas(*GastosMensaisImpressao.objects.order_by('-data', '-pk'))
    for r in registos:
        r.pode_alterar = not r.verificado  # nas impressões, qualquer pessoa do grupo altera enquanto não for verificado
    return render(request, TEMPLATES + 'impressoes.html', {'registos': registos, 'area': AREAS['impressoes']})


def _formulario_impressao(request, instancia=None):
    form = GastosImpressaoForm(request.POST or None, instance=instancia)
    if request.method == 'POST' and form.is_valid():
        registo = form.save(commit=False)
        registo.marcar_registo(request.user)
        registo.save()
        return JsonResponse({'success': True})
    action = reverse('unidade_gastos_impressoes_editar', args=[instancia.pk]) if instancia else reverse('unidade_gastos_impressoes_adicionar')
    titulo = 'Editar registo de impressões' if instancia else 'Adicionar registo de impressões'
    return _modal(request, 'form.html', {'form': form, 'titulo': titulo, 'action': action, 'objeto': instancia})


def _pode_alterar(registo, user, seclog):
    """Água, gás e eletricidade: só quem fez o registo o pode alterar/apagar enquanto não for verificado; a Secção
    Logística pode sempre (os verificados corrige-os em Contagens/Registos). Nas impressões basta não estar verificado."""
    if registo.verificado:
        return False
    return seclog or (registo.registado_por_id is not None and registo.registado_por_id == user.pk)


def _bloqueado(request, titulo, registo):
    if registo.verificado:
        return _modal_confirmar(request, titulo, 'Este registo já foi verificado pela Secção Logística e não pode ser alterado.',
                                aviso='Se for necessário corrigir, contacte a Secção Logística.', bloquear=True)
    _pessoas(registo)
    return _modal_confirmar(request, titulo, f'Este registo foi feito por {registo.nome_registado_por or "outra pessoa"}. '
                                             'Só quem o registou (ou a Secção Logística) o pode alterar ou apagar.', bloquear=True)


@_requer(gastos_pode_impressoes)
def unidade_gastos_impressoes_adicionar(request):
    if not _ajax(request):
        return HttpResponseRedirect(reverse('unidade_gastos_impressoes'))
    return _formulario_impressao(request)


@_requer(gastos_pode_impressoes)
def unidade_gastos_impressoes_editar(request, pk):
    registo = get_object_or_404(GastosMensaisImpressao, pk=pk)
    if not _ajax(request):
        return HttpResponseRedirect(reverse('unidade_gastos_impressoes'))
    if registo.verificado:
        return _bloqueado(request, 'Editar registo de impressões', registo)
    return _formulario_impressao(request, registo)


@_requer(gastos_pode_impressoes)
def unidade_gastos_impressoes_apagar(request, pk):
    registo = get_object_or_404(GastosMensaisImpressao, pk=pk)
    if not _ajax(request):
        return HttpResponseRedirect(reverse('unidade_gastos_impressoes'))
    if registo.verificado:
        return _bloqueado(request, 'Apagar registo de impressões', registo)
    if request.method == 'POST':
        registo.delete()
        return JsonResponse({'success': True})
    return _modal_confirmar(
        request, 'Apagar registo de impressões', 'Tem a certeza que pretende apagar este registo de impressões?',
        reverse('unidade_gastos_impressoes_apagar', args=[pk]),
        detalhes=[('Mês', _rotulo_mes(registo.data.year, registo.data.month) if registo.data else '—'),
                  ('Preto/Branco', registo.pb), ('Cores', registo.cores)],
    )


# ---------------------------------------------------------------- registo: água, gás e eletricidade (calendário)

def _estados_contadores(tipo, inicio, fim):
    """Estado de cada dia: vazio, pendente (por verificar), incompleto (faltam contagens) ou verificado."""
    contadores = {c.pk: set(c.horas_ordenadas) for c in GastosContador.objects.filter(tipo=tipo, ativo=True)}
    dias = defaultdict(lambda: {'feitas': set(), 'por_verificar': 0, 'total': 0})
    for contador_id, dia, hora, verificado_em in (GastosContagem.objects.filter(contador__tipo=tipo, data__range=(inicio, fim))
                                                    .values_list('contador_id', 'data', 'hora', 'verificado_em')):
        info = dias[dia]
        info['feitas'].add((contador_id, hora.strftime('%H:%M')))
        info['total'] += 1
        info['por_verificar'] += verificado_em is None
    esperadas = {(c, h) for c, horas in contadores.items() for h in horas}
    estados = {}
    for dia, info in dias.items():
        em_falta = len(esperadas - info['feitas'])
        if em_falta:
            estados[dia] = {'estado': 'incompleto', 'texto': f'Incompleto ({len(esperadas) - em_falta}/{len(esperadas)})'}
        elif info['por_verificar']:
            estados[dia] = {'estado': 'pendente', 'texto': 'Por verificar'}
        else:
            estados[dia] = {'estado': 'verificado', 'texto': 'Verificado SecLog'}
        estados[dia]['total'] = info['total']
    return estados


def _estados_gas(inicio, fim):
    estados = {}
    for dia, verificado_em in GastosGasMovimento.objects.filter(data__range=(inicio, fim)).values_list('data', 'verificado_em'):
        info = estados.setdefault(dia, {'estado': 'verificado', 'texto': 'Verificado SecLog', 'total': 0})
        info['total'] += 1
        if verificado_em is None:
            info.update(estado='pendente', texto='Por verificar')
    return estados


@_requer(gastos_pode_consumos)
def unidade_gastos_registo(request, area):
    """Calendário do mês: cada dia mostra o estado das contagens; clicar no dia abre o modal de registo."""
    dados_area = _area(area, AREAS_CALENDARIO)
    hoje = timezone.localdate()
    ano, mes = _ler_mes(request.GET.get('mes'), (hoje.year, hoje.month))
    semanas = calendar.Calendar(firstweekday=0).monthdatescalendar(ano, mes)
    inicio, fim = semanas[0][0], semanas[-1][-1]
    estados = _estados_gas(inicio, fim) if area == 'gas' else _estados_contadores(dados_area['tipo'], inicio, fim)
    if area == 'agua':
        # alerta no dia da contagem que revela o gasto acima do limite
        for (_, dia), analise in analise_agua(inicio, fim).items():
            if analise['alerta'] and dia in estados:
                estados[dia]['alertas'] = estados[dia].get('alertas', 0) + 1
    if area in ('agua', 'luz'):
        # gasto negativo: leitura inferior à anterior (possível contagem mal feita)
        for _, dia in contagens_negativas(dados_area['tipo'], inicio, fim).values():
            if dia in estados:
                estados[dia]['negativos'] = estados[dia].get('negativos', 0) + 1
    calendario = [[{
        'dia': d, 'do_mes': d.month == mes, 'hoje': d == hoje, 'futuro': d > hoje,
        'info': estados.get(d, {'estado': 'vazio', 'texto': 'Sem contagens', 'total': 0}),
        'url': reverse('unidade_gastos_registo_dia', args=[area, d.year, d.month, d.day]),
    } for d in semana] for semana in semanas]

    if area == 'gas':
        n_itens = GastosGasDeposito.objects.filter(ativo=True).count()
    else:
        n_itens = GastosContador.objects.filter(tipo=dados_area['tipo'], ativo=True).count()
    anterior, seguinte = _mes_seguinte(ano, mes, -1), _mes_seguinte(ano, mes, 1)
    return render(request, TEMPLATES + 'registo.html', {
        'area': dados_area,
        'calendario': calendario,
        'titulo_mes': f'{MESES_EXTENSO[mes - 1]} {ano}',
        'mes_anterior': f'{anterior[0]}-{anterior[1]:02d}',
        'mes_seguinte': f'{seguinte[0]}-{seguinte[1]:02d}',
        'mes_atual': f'{hoje.year}-{hoje.month:02d}',
        'e_mes_atual': (ano, mes) == (hoje.year, hoje.month),
        'n_itens': n_itens,
        'dias_semana': ('Segunda', 'Terça', 'Quarta', 'Quinta', 'Sexta', 'Sábado', 'Domingo'),
    })


def _decimal(texto):
    texto = (texto or '').strip().replace(' ', '').replace(',', '.')
    if not texto:
        return None
    try:
        valor = Decimal(texto)
    except InvalidOperation:
        raise ValueError('Valor inválido.')
    if not valor.is_finite() or valor < 0:
        raise ValueError('O valor não pode ser negativo.')
    if valor >= Decimal('1e12'):
        raise ValueError('Valor demasiado grande.')
    return valor.quantize(Decimal('0.01'))


def _dia_contadores(request, area, dia):
    dados_area = AREAS[area]
    contagens = {}
    for c in GastosContagem.objects.filter(contador__tipo=dados_area['tipo'], data=dia).select_related('contador'):
        contagens[(c.contador_id, c.hora.strftime('%H:%M'))] = c
    ids_com_contagens = {contador_id for contador_id, _ in contagens}
    contadores = [c for c in GastosContador.objects.filter(tipo=dados_area['tipo']).order_by('ordem', 'nome')
                  if c.ativo or c.pk in ids_com_contagens]
    _pessoas(*contagens.values())

    linhas, erros = [], 0
    seclog = gastos_pode_validar(request.user)
    analise = analise_agua(dia, dia) if area == 'agua' else {}
    negativas = contagens_negativas(dados_area['tipo'], dia, dia)
    for contador in contadores:
        horas = sorted(set(contador.horas_ordenadas if contador.ativo else []) | {h for (cid, h) in contagens if cid == contador.pk})
        anterior = (GastosContagem.objects.filter(contador=contador, data__lt=dia).order_by('-data', '-hora').first())
        caixas = []
        for hora in horas:
            existente = contagens.get((contador.pk, hora))
            nome = f'c_{contador.pk}_{hora.replace(":", "")}'
            bloqueada = bool(existente) and not _pode_alterar(existente, request.user, seclog)
            caixa = {'hora': hora, 'nome': nome, 'contagem': existente, 'erro': '', 'bloqueada': bloqueada,
                     'valor': request.POST.get(nome, '') if request.method == 'POST' and not bloqueada else (existente.leitura if existente else '')}
            if request.method == 'POST' and not bloqueada:
                try:
                    caixa['novo'] = _decimal(request.POST.get(nome))
                except ValueError as erro:
                    caixa['erro'] = str(erro)
                    erros += 1
            if existente and existente.pk in negativas:
                caixa['negativo'] = negativas[existente.pk][0]
            caixas.append(caixa)
        linhas.append({'contador': contador, 'caixas': caixas, 'anterior': anterior,
                       'analise': analise.get((contador.pk, dia)), 'rotulo_noite': rotulo_gasto_noite([contador])})

    if request.method == 'POST' and not erros:
        with transaction.atomic():
            for linha in linhas:
                for caixa in linha['caixas']:
                    existente, novo = caixa['contagem'], caixa.get('novo')
                    if caixa['bloqueada']:
                        continue
                    if existente and novo is None:
                        existente.delete()
                    elif existente and novo != existente.leitura:
                        existente.leitura = novo
                        existente.marcar_registo(request.user)
                        existente.save()
                    elif not existente and novo is not None:
                        hora = datetime.strptime(caixa['hora'], '%H:%M').time()
                        contagem = GastosContagem(contador=linha['contador'], data=dia, hora=hora, leitura=novo)
                        contagem.marcar_registo(request.user)
                        contagem.save()
        return JsonResponse({'success': True})

    return _modal(request, 'dia_contadores.html', {
        'area': dados_area, 'dia': dia, 'linhas': linhas, 'erros': erros,
        'action': reverse('unidade_gastos_registo_dia', args=[area, dia.year, dia.month, dia.day]),
    })


GAS_CAMPOS = ('tipo', 'documento', 'valor', 'existencia')


def _ler_movimento(request, prefixo):
    """Lê uma linha de movimento de gás do POST. Devolve (dados, erros, preenchida)."""
    dados = {campo: (request.POST.get(f'{prefixo}_{campo}') or '').strip() for campo in GAS_CAMPOS}
    preenchida = any(dados.values())
    erros = {}
    if not preenchida:
        return dados, erros, False
    if dados['tipo'] not in (GastosGasMovimento.ENTRADA, GastosGasMovimento.SAIDA):
        erros['tipo'] = 'Escolha o tipo.'
    for campo in ('valor', 'existencia'):
        try:
            dados[campo + '_decimal'] = _decimal(dados[campo])
            if dados[campo + '_decimal'] is None:
                erros[campo] = 'Obrigatório.'
        except ValueError as erro:
            erros[campo] = str(erro)
    dados['documento'] = dados['documento'][:255]
    return dados, erros, True


def _dia_gas(request, dia):
    movimentos = list(GastosGasMovimento.objects.filter(data=dia).order_by('pk'))
    _pessoas(*movimentos)
    com_movimentos = {m.deposito_id for m in movimentos}
    depositos = [d for d in GastosGasDeposito.objects.order_by('ordem', 'nome') if d.ativo or d.pk in com_movimentos]

    blocos, n_erros, a_gravar = [], 0, []
    seclog = gastos_pode_validar(request.user)
    for deposito in depositos:
        linhas = []
        for m in (m for m in movimentos if m.deposito_id == deposito.pk):
            linha = {'movimento': m, 'prefixo': f'm_{m.pk}', 'erros': {},
                     'dados': {'tipo': m.tipo, 'documento': m.documento, 'valor': m.valor, 'existencia': m.existencia},
                     'bloqueada': not _pode_alterar(m, request.user, seclog)}
            if request.method == 'POST' and not linha['bloqueada']:
                linha['apagar'] = bool(request.POST.get(f'm_{m.pk}_apagar'))
                dados, erros, _ = _ler_movimento(request, linha['prefixo'])
                linha['dados'] = dados
                if not linha['apagar']:
                    linha['erros'] = erros
                    n_erros += len(erros)
                a_gravar.append((linha, deposito))
            linhas.append(linha)
        nova = {'movimento': None, 'prefixo': f'n_{deposito.pk}', 'erros': {}, 'dados': {}}
        if deposito.ativo:
            if request.method == 'POST':
                dados, erros, preenchida = _ler_movimento(request, nova['prefixo'])
                nova['dados'] = dados
                if preenchida:
                    nova['erros'] = erros
                    n_erros += len(erros)
                    a_gravar.append((nova, deposito))
            linhas.append(nova)
        ultimo = (GastosGasMovimento.objects.filter(deposito=deposito, data__lte=dia)
                  .exclude(pk__in=[m.pk for m in movimentos]).order_by('-data', '-pk').first())
        base = movimentos and [m for m in movimentos if m.deposito_id == deposito.pk]
        referencia = base[-1] if base else ultimo
        blocos.append({'deposito': deposito, 'linhas': linhas, 'referencia': referencia})

    if request.method == 'POST' and not n_erros:
        with transaction.atomic():
            for linha, deposito in a_gravar:
                movimento = linha['movimento']
                if movimento and linha.get('apagar'):
                    movimento.delete()
                    continue
                dados = linha['dados']
                movimento = movimento or GastosGasMovimento(deposito=deposito, data=dia)
                novos = (dados['tipo'], dados['documento'], dados['valor_decimal'], dados['existencia_decimal'])
                if movimento.pk and novos == (movimento.tipo, movimento.documento, movimento.valor, movimento.existencia):
                    continue
                movimento.tipo, movimento.documento, movimento.valor, movimento.existencia = novos
                movimento.marcar_registo(request.user)
                movimento.save()
        return JsonResponse({'success': True})

    return _modal(request, 'dia_gas.html', {
        'area': AREAS['gas'], 'dia': dia, 'blocos': blocos, 'erros': n_erros, 'tipos': GastosGasMovimento.TIPOS,
        'action': reverse('unidade_gastos_registo_dia', args=['gas', dia.year, dia.month, dia.day]),
    })


@_requer(gastos_pode_consumos)
def unidade_gastos_registo_dia(request, area, ano, mes, dia):
    _area(area, AREAS_CALENDARIO)
    if not _ajax(request):
        return HttpResponseRedirect(reverse('unidade_gastos_registo', args=[area]) + f'?mes={ano}-{mes:02d}')
    try:
        data = date(ano, mes, dia)
    except ValueError:
        raise Http404
    if data > timezone.localdate():
        return _modal_confirmar(request, 'Registo de contagens', 'Não é possível registar contagens de dias futuros.', bloquear=True)
    return _dia_gas(request, data) if area == 'gas' else _dia_contadores(request, area, data)


# ---------------------------------------------------------------- Secção Logística: Contagens/Registos

ESTADOS_FILTRO = (('pendentes', 'Por verificar'), ('verificados', 'Verificados'), ('todos', 'Todos'))


def _qs_area(area):
    if area == 'impressoes':
        return GastosMensaisImpressao.objects.all()
    if area == 'gas':
        return GastosGasMovimento.objects.select_related('deposito')
    return GastosContagem.objects.filter(contador__tipo=AREAS[area]['tipo']).select_related('contador')


def _diferencas(contagens):
    """Consumo desde a leitura anterior do mesmo contador, para cada contagem mostrada."""
    if not contagens:
        return
    desde = min(c.data for c in contagens) - timedelta(days=400)
    ate = max(c.data for c in contagens)
    anteriores = {}
    diferencas = {}
    for pk, contador_id, leitura in (GastosContagem.objects
                                     .filter(contador_id__in={c.contador_id for c in contagens}, data__range=(desde, ate))
                                     .order_by('contador_id', 'data', 'hora').values_list('pk', 'contador_id', 'leitura')):
        if contador_id in anteriores:
            diferencas[pk] = leitura - anteriores[contador_id]
        anteriores[contador_id] = leitura
    for c in contagens:
        c.diferenca = diferencas.get(c.pk)


@_requer(gastos_pode_validar)
def unidade_gastos_validacao(request):
    pendentes = gastos_contagens_pendentes()
    area = request.GET.get('area')
    if area not in AREAS:
        area = next((a for a in AREAS if pendentes[a]), 'impressoes')
    estado = request.GET.get('estado') if request.GET.get('estado') in dict(ESTADOS_FILTRO) else 'pendentes'
    hoje = timezone.localdate()
    ano, mes = _ler_mes(request.GET.get('mes'), (hoje.year, hoje.month))
    texto_mes = (request.GET.get('mes') or '').strip()
    if area == 'impressoes' and texto_mes.isdigit() and 2000 <= int(texto_mes) <= 2100:
        ano = int(texto_mes)  # nas Impressões o filtro é só o ano

    registos = _qs_area(area)
    if estado == 'pendentes':
        registos = registos.filter(verificado_em__isnull=True)
    else:
        if estado == 'verificados':
            registos = registos.filter(verificado_em__isnull=False)
        registos = registos.filter(data__year=ano) if area == 'impressoes' else registos.filter(data__year=ano, data__month=mes)
    ordem = {'impressoes': ('-data', '-pk'), 'gas': ('-data', 'deposito__ordem', '-pk')}.get(area, ('-data', '-hora', 'contador__ordem'))
    registos = _pessoas(*registos.order_by(*ordem))
    if area != 'impressoes' and registos:
        # dia da semana por baixo da data: fins de semana e feriados (FeriadosGlobal) a vermelho
        from modulos.administracao.models import FeriadosGlobal
        datas = {r.data for r in registos}
        feriados = dict(FeriadosGlobal.objects.filter(data__in=datas).values_list('data', 'descricao'))
        for r in registos:
            r.feriado = (feriados[r.data] or '') if r.data in feriados else None
            r.dia_reduzido = r.data.weekday() >= 5 or r.data in feriados
    if area in ('agua', 'luz'):
        _diferencas(registos)
    rotulo_noite = ''
    if area == 'agua':
        # análise (gasto 24h / noturno e alerta) na linha da 1.ª contagem de cada dia
        if registos:
            analise = analise_agua(min(r.data for r in registos), max(r.data for r in registos), {r.contador_id for r in registos})
            for r in registos:
                dados = analise.get((r.contador_id, r.data))
                r.analise = dados if dados and dados['pk'] == r.pk else None
        rotulo_noite = rotulo_gasto_noite(GastosContador.objects.filter(tipo=GastosContador.AGUA, ativo=True))

    contexto = {
        'areas': [{**a, 'pendentes': pendentes[a['chave']], 'negativos': pendentes.get('negativos_' + a['chave'], 0)} for a in AREAS.values()],
        'area': {**AREAS[area], 'pendentes': pendentes[area]},
        'pendentes': pendentes,
        'estado': estado,
        'estados': ESTADOS_FILTRO,
        'mes': f'{ano}-{mes:02d}',
        'ano': ano,
        'registos': registos,
        'rotulo_noite': rotulo_noite,
    }
    if area == 'impressoes':
        limites = GastosLimitesImpressao.atual()
        limites.nome_alterado_por = quem(limites.alterado_por) if limites.alterado_por_id else ''
        contexto['limites_impressoes'] = limites
    if area in ('agua', 'luz'):
        contadores = GastosContador.objects.filter(tipo=AREAS[area]['tipo']).annotate(n=Count('contagens')).order_by('-ativo', 'ordem', 'nome')
        contexto['itens_admin'] = contadores
        contexto['n_desativados'] = sum(1 for c in contadores if not c.ativo)
    elif area == 'gas':
        depositos = GastosGasDeposito.objects.annotate(n=Count('movimentos')).order_by('-ativo', 'ordem', 'nome')
        contexto['itens_admin'] = depositos
        contexto['n_desativados'] = sum(1 for d in depositos if not d.ativo)
    return render(request, TEMPLATES + 'validacao.html', contexto)


def _descrever(area, registo):
    if area == 'impressoes':
        return [('Mês', _rotulo_mes(registo.data.year, registo.data.month) if registo.data else '—'),
                ('Preto/Branco', registo.pb), ('Cores', registo.cores)]
    if area == 'gas':
        return [('Dia', registo.data.strftime('%d/%m/%Y')), ('Depósito', registo.deposito), ('Tipo', registo.get_tipo_display()),
                ('Documento', registo.documento or '—'), ('Valor', f'{registo.valor} L'), ('Existência', f'{registo.existencia} L')]
    return [('Dia', f'{registo.data.strftime("%d/%m/%Y")} às {registo.hora.strftime("%H:%M")}'), ('Contador', registo.contador.nome),
            ('Leitura', f'{registo.leitura} {registo.contador.unidade_medida}')]


@_requer(gastos_pode_validar)
def unidade_gastos_validacao_verificar(request, area, pk):
    _area(area)
    registo = get_object_or_404(_qs_area(area), pk=pk)
    if not _ajax(request):
        return HttpResponseRedirect(reverse('unidade_gastos_validacao') + f'?area={area}')
    if registo.verificado:
        return _modal_confirmar(request, 'Verificar registo', 'Este registo já está verificado.', bloquear=True)
    if request.method == 'POST':
        registo.marcar_verificado(request.user)
        registo.save(update_fields=['verificado_por', 'verificado_em'])
        return JsonResponse({'success': True})
    _pessoas(registo)
    detalhes = _descrever(area, registo) + [('Registado por', f'{registo.nome_registado_por or "—"} em {timezone.localtime(registo.registado_em).strftime("%d/%m/%Y %H:%M") if registo.registado_em else "—"}')]
    return _modal_confirmar(request, f'Verificar registo — {AREAS[area]["titulo"]}', 'Confirma que este registo está correto e pode ser validado?',
                            reverse('unidade_gastos_validacao_verificar', args=[area, pk]), detalhes=detalhes,
                            aviso='Depois de verificado, o registo passa a contar na visualização dos Gastos Mensais e deixa de poder ser alterado por quem o registou.',
                            botao='verificar')


@_requer(gastos_pode_validar)
def unidade_gastos_validacao_apagar(request, area, pk):
    """A Secção Logística apaga registos por verificar; os verificados têm primeiro de ter a verificação anulada."""
    _area(area)
    registo = get_object_or_404(_qs_area(area), pk=pk)
    if not _ajax(request):
        return HttpResponseRedirect(reverse('unidade_gastos_validacao') + f'?area={area}')
    if registo.verificado:
        return _modal_confirmar(request, 'Apagar registo', 'Este registo está verificado e não pode ser apagado.',
                                aviso='Anule primeiro a verificação e depois apague o registo.', bloquear=True)
    if request.method == 'POST':
        registo.delete()
        return JsonResponse({'success': True})
    _pessoas(registo)
    detalhes = _descrever(area, registo) + [('Registado por', f'{registo.nome_registado_por or "—"} em {timezone.localtime(registo.registado_em).strftime("%d/%m/%Y %H:%M") if registo.registado_em else "—"}')]
    return _modal_confirmar(request, f'Apagar registo — {AREAS[area]["titulo"]}', 'Tem a certeza que pretende apagar este registo?',
                            reverse('unidade_gastos_validacao_apagar', args=[area, pk]), detalhes=detalhes)


@_requer(gastos_pode_validar)
def unidade_gastos_validacao_anular(request, area, pk):
    """Anula a verificação: o registo volta a «Por verificar», sai dos gráficos e quem o registou volta a poder alterá-lo."""
    _area(area)
    registo = get_object_or_404(_qs_area(area), pk=pk)
    if not _ajax(request):
        return HttpResponseRedirect(reverse('unidade_gastos_validacao') + f'?area={area}')
    if not registo.verificado:
        return _modal_confirmar(request, 'Anular verificação', 'Este registo não está verificado.', bloquear=True)
    if request.method == 'POST':
        registo.verificado_por, registo.verificado_em = None, None
        registo.save(update_fields=['verificado_por', 'verificado_em'])  # fica no histórico (auditlog)
        return JsonResponse({'success': True})
    _pessoas(registo)
    detalhes = _descrever(area, registo) + [('Verificado por', f'{registo.nome_verificado_por or "—"} em {timezone.localtime(registo.verificado_em).strftime("%d/%m/%Y %H:%M")}')]
    return _modal_confirmar(request, f'Anular verificação — {AREAS[area]["titulo"]}', 'Pretende anular a verificação deste registo?',
                            reverse('unidade_gastos_validacao_anular', args=[area, pk]), detalhes=detalhes,
                            aviso='O registo volta a ficar «Por verificar», deixa de contar nos gráficos dos Gastos Mensais e quem o registou volta a poder alterá-lo.',
                            botao='anular')


@_requer(gastos_pode_validar)
def unidade_gastos_validacao_verificar_todos(request, area):
    _area(area)
    if not _ajax(request):
        return HttpResponseRedirect(reverse('unidade_gastos_validacao') + f'?area={area}')
    pendentes = _qs_area(area).filter(verificado_em__isnull=True)
    n = pendentes.count()
    if not n:
        return _modal_confirmar(request, 'Verificar todos', 'Não há registos por verificar.', bloquear=True)
    if request.method == 'POST':
        with transaction.atomic():
            for registo in pendentes:  # um a um, para ficar no histórico (auditlog)
                registo.marcar_verificado(request.user)
                registo.save(update_fields=['verificado_por', 'verificado_em'])
        return JsonResponse({'success': True})
    return _modal_confirmar(request, f'Verificar todos — {AREAS[area]["titulo"]}',
                            f'Confirma a verificação de {n} registo{"s" if n != 1 else ""} por verificar?',
                            reverse('unidade_gastos_validacao_verificar_todos', args=[area]),
                            aviso='Confirme antes, na tabela, que os valores estão corretos.', botao='verificar')


@_requer(gastos_pode_validar)
def unidade_gastos_validacao_editar(request, area, pk):
    _area(area)
    registo = get_object_or_404(_qs_area(area), pk=pk)
    if not _ajax(request):
        return HttpResponseRedirect(reverse('unidade_gastos_validacao') + f'?area={area}')
    form_class = {'impressoes': GastosImpressaoSecLogForm, 'gas': GastosGasMovimentoSecLogForm}.get(area, GastosContagemSecLogForm)
    form = form_class(request.POST or None, instance=registo)
    if registo.verificado:
        del form.fields['verificar']
    if request.method == 'POST' and form.is_valid():
        registo = form.save(commit=False)
        registo.marcar_registo(request.user)
        if form.cleaned_data.get('verificar'):
            registo.marcar_verificado(request.user)
        registo.save()
        return JsonResponse({'success': True})
    _pessoas(registo)
    contexto_registo = [] if area == 'impressoes' else _descrever(area, registo)[:2]
    return _modal(request, 'form.html', {
        'form': form, 'titulo': f'Editar registo — {AREAS[area]["titulo"]}', 'objeto': registo,
        'action': reverse('unidade_gastos_validacao_editar', args=[area, pk]), 'detalhes': contexto_registo,
        'mostrar_auditoria': True,
    })


# ---------------------------------------------------------------- Secção Logística: contadores e depósitos

ADMIN = {
    'contadores': {'modelo': GastosContador, 'form': GastosContadorForm, 'nome': 'contador', 'relacao': 'contagens', 'registos': 'contagem(ns)'},
    'depositos': {'modelo': GastosGasDeposito, 'form': GastosGasDepositoForm, 'nome': 'depósito', 'relacao': 'movimentos', 'registos': 'movimento(s)'},
}


def _admin(tipo):
    if tipo not in ADMIN:
        raise Http404
    return ADMIN[tipo]


def _area_admin(objeto):
    if isinstance(objeto, GastosGasDeposito):
        return 'gas'
    return 'agua' if objeto.tipo == GastosContador.AGUA else 'luz'


def _voltar_validacao(area):
    return HttpResponseRedirect(reverse('unidade_gastos_validacao') + f'?area={area}')


@_requer(gastos_pode_validar)
def unidade_gastos_admin_limites_impressoes(request):
    """Limites mensais de impressões (P/B e cores), mostrados como linha no gráfico dos Gastos Mensais."""
    if not _ajax(request):
        return _voltar_validacao('impressoes')
    form = GastosLimitesImpressaoForm(request.POST or None, instance=GastosLimitesImpressao.atual())
    if request.method == 'POST' and form.is_valid():
        limites = form.save(commit=False)
        limites.alterado_por, limites.alterado_em = request.user, timezone.now()
        limites.save()
        return JsonResponse({'success': True})
    return _modal(request, 'form.html', {'form': form, 'titulo': 'Limites mensais de impressões',
                                         'action': reverse('unidade_gastos_admin_limites_impressoes')})


@_requer(gastos_pode_validar)
def unidade_gastos_admin_adicionar(request, tipo):
    config = _admin(tipo)
    instancia = config['modelo']()
    if tipo == 'contadores':
        instancia.tipo = request.GET.get('tipo') or request.POST.get('tipo')
        if instancia.tipo not in dict(GastosContador.TIPOS):
            raise Http404
    area = _area_admin(instancia)
    if not _ajax(request):
        return _voltar_validacao(area)
    from django.db.models import Max
    filtro = {'tipo': instancia.tipo} if tipo == 'contadores' else {}
    instancia.ordem = (config['modelo'].objects.filter(**filtro).aggregate(m=Max('ordem'))['m'] or 0) + 1
    form = config['form'](request.POST or None, instance=instancia)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    action = reverse('unidade_gastos_admin_adicionar', args=[tipo]) + (f'?tipo={instancia.tipo}' if tipo == 'contadores' else '')
    titulo = f'Adicionar contador — {AREAS[area]["titulo"]}' if tipo == 'contadores' else 'Adicionar depósito de gás'
    return _modal(request, 'form.html', {'form': form, 'titulo': titulo, 'action': action, 'objeto': None})


@_requer(gastos_pode_validar)
def unidade_gastos_admin_editar(request, tipo, pk):
    config = _admin(tipo)
    objeto = get_object_or_404(config['modelo'], pk=pk)
    if not _ajax(request):
        return _voltar_validacao(_area_admin(objeto))
    form = config['form'](request.POST or None, instance=objeto)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _modal(request, 'form.html', {'form': form, 'titulo': f'Editar {config["nome"]} «{objeto.nome}»',
                                         'action': reverse('unidade_gastos_admin_editar', args=[tipo, pk]), 'objeto': objeto})


@_requer(gastos_pode_validar)
def unidade_gastos_admin_apagar(request, tipo, pk):
    config = _admin(tipo)
    objeto = get_object_or_404(config['modelo'], pk=pk)
    if not _ajax(request):
        return _voltar_validacao(_area_admin(objeto))
    n = getattr(objeto, config['relacao']).count()
    if n:
        return _modal_confirmar(request, f'Apagar {config["nome"]}',
                                f'Não é possível apagar o {config["nome"]} «{objeto.nome}» porque tem {n} {config["registos"]} associado(s).',
                                aviso=f'Pode desativar o {config["nome"]}: deixa de aparecer no registo, mas mantém o histórico.', bloquear=True)
    if request.method == 'POST':
        objeto.delete()
        return JsonResponse({'success': True})
    return _modal_confirmar(request, f'Apagar {config["nome"]}', f'Tem a certeza que pretende apagar o {config["nome"]} «{objeto.nome}»?',
                            reverse('unidade_gastos_admin_apagar', args=[tipo, pk]))


@_requer(gastos_pode_validar)
def unidade_gastos_admin_estado(request, tipo, pk):
    """Desativa (sai da lista de registo, mantém o histórico) ou volta a ativar um contador/depósito."""
    config = _admin(tipo)
    objeto = get_object_or_404(config['modelo'], pk=pk)
    if not _ajax(request):
        return _voltar_validacao(_area_admin(objeto))
    if request.method == 'POST':
        objeto.ativo = not objeto.ativo
        objeto.save(update_fields=['ativo'])
        return JsonResponse({'success': True})
    if objeto.ativo:
        return _modal_confirmar(request, f'Desativar {config["nome"]}', f'Pretende desativar o {config["nome"]} «{objeto.nome}»?',
                                reverse('unidade_gastos_admin_estado', args=[tipo, pk]),
                                aviso='Deixa de aparecer no registo das contagens. Os registos já feitos mantêm-se e pode voltar a ativá-lo.',
                                botao='desativar')
    return _modal_confirmar(request, f'Ativar {config["nome"]}', f'Pretende voltar a ativar o {config["nome"]} «{objeto.nome}»?',
                            reverse('unidade_gastos_admin_estado', args=[tipo, pk]), botao='ativar')
