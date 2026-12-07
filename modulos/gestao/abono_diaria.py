"""Abono de diária (comunicação de serviço) das secretarias das subunidades.

Uma só view e um só template para CCS, CompGE e subunidades do BTm; cada secretaria só
difere na subunidade (AREAS). As views de cada módulo mantêm o URL e a permissão e delegam aqui.
"""
import calendar
from datetime import date, timedelta

from django.shortcuts import render
from django.utils import timezone

from modulos.pessoas.vinculadas.models import PessoaVinculadaSituacaoDiariaIndividual
from modulos.anos import anos_aplicacao

UNIDADE = 'Regimento de Transmissões'
MESES = ['Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho', 'Julho', 'Agosto',
         'Setembro', 'Outubro', 'Novembro', 'Dezembro']

# área -> (abreviatura da subunidade na colocação, nome no assunto)
AREAS = {
    'ccs': ('CCS', 'CCS'),
    'compge': ('CompGE', 'CompGE'),
    'btm_ccs': ('BTm/CCS', 'CCS/BTm'),
    'btm_ctm': ('BTm/CTm', 'CTm'),
    'btm_ctmap': ('BTm/CTmAp', 'CTmAp'),
}

# Secções do documento: (observação da situação diária, título).
# Refeitório, Plantão e Socorrista Dia estavam desativados no documento antigo.
SECCOES = [
    ('Quarteleiro', 'Arrecadação de Material de Guerra'),
]


def _mes_pedido(request):
    """Mês e ano escolhidos (?mes=&ano=, ou o antigo ?data=mm/aaaa); por omissão, o mês atual."""
    hoje = timezone.localdate()
    try:
        if request.GET.get('data'):
            mes, ano = (int(x) for x in request.GET['data'].split('/'))
        else:
            mes, ano = int(request.GET.get('mes', hoje.month)), int(request.GET.get('ano', hoje.year))
        date(ano, mes, 1)
    except (ValueError, TypeError):
        mes, ano = hoje.month, hoje.year
    return mes, ano


def _dias_no_mes(situacao, inicio, fim):
    """Dias do mês abonados pela situação: do dia de início até à véspera do dia de fim."""
    primeiro = max(timezone.localtime(situacao.data_hora_inicio).date(), inicio)
    ultimo_exclusivo = min(timezone.localtime(situacao.data_hora_fim).date(), fim + timedelta(days=1))
    return {primeiro + timedelta(days=n) for n in range((ultimo_exclusivo - primeiro).days)}


def abono_diaria(request, area):
    abreviatura, nome_subunidade = AREAS[area]
    mes, ano = _mes_pedido(request)
    inicio = date(ano, mes, 1)
    fim = date(ano, mes, calendar.monthrange(ano, mes)[1])

    situacoes = (
        PessoaVinculadaSituacaoDiariaIndividual.objects
        .filter(
            user__pessoa_vinculada__conta_administrativa=False,
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso=UNIDADE,
            user__pessoa_vinculada_colocacao__subunidade__abreviatura=abreviatura,
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual='Ativo',
            situacao_diaria__observacoes__in=[obs for obs, _ in SECCOES],
            data_hora_inicio__date__lte=fim,
            data_hora_fim__date__gt=inicio,
        )
        .select_related(
            'situacao_diaria',
            'user__pessoa_vinculada',
            'user__pessoa_vinculada_identificacao__posto_categoria_civil',
            'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
            'user__pessoa_vinculada_carreira_qualificacao__arma_servico',
        )
        .order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'data_hora_inicio')
    )

    # Uma linha por pessoa e secção, com os dias abonados no mês
    linhas = {obs: {} for obs, _ in SECCOES}
    for situacao in situacoes:
        dias = _dias_no_mes(situacao, inicio, fim)
        if not dias:
            continue
        por_pessoa = linhas[situacao.situacao_diaria.observacoes]
        linha = por_pessoa.setdefault(situacao.user_id, {'user': situacao.user, 'dias': set()})
        linha['dias'] |= dias

    seccoes = []
    for obs, titulo in SECCOES:
        registos = []
        for linha in linhas[obs].values():
            dias = sorted(d.day for d in linha['dias'])
            registos.append({'user': linha['user'], 'dias': ', '.join(map(str, dias)), 'total': len(dias)})
        seccoes.append({'titulo': titulo, 'registos': registos})

    return render(request, 'gestao/comum/situacoes_diarias/gestao/coletivo/abono_diaria/abono_diaria.html', {
        'mes': mes,
        'ano': ano,
        'nome_mes': MESES[mes - 1],
        'meses': list(enumerate(MESES, start=1)),
        'anos': anos_aplicacao(),
        'nome_subunidade': nome_subunidade,
        'seccoes': seccoes,
    })
