"""Histórico de versões do GesRUD (mostrado no modal do rodapé, ao clicar no logótipo).

Para lançar uma versão nova, acrescentar uma entrada NO TOPO da lista (a primeira é a versão atual).
Cada entrada: versao, data, titulo e itens (o que foi implementado).
A entrada {'reticencias': True} marca versões intermédias ainda por registar.
"""
from datetime import date

VERSOES = [
    {
        'versao': '7.1',
        'data': date(2026, 12, 12),
        'titulo': 'Sistema de registo e controlo das contagens da Unidade',
        'itens': [
            'Registo dos consumos de impressões, água, gás e eletricidade pelas entidades que efetuam registos.',
            'Verificação dos registos pela Secção Logística antes de serem considerados.',
            'Alertas de consumos anormais.',
            'Gráficos de consumos por período.',
        ],
    },
    {'reticencias': True},
    {
        'versao': '1',
        'data': date(2019, 7, 15),
        'titulo': 'Implementação do sistema de marcação individual de refeições',
        'itens': [],
    },
]

VERSAO_ATUAL = next(v['versao'] for v in VERSOES if 'versao' in v)
