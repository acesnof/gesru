"""Histórico de versões do GesRUD (modal «Histórico de atualizações», aberto pelo logótipo da barra lateral).

Para lançar uma versão nova, acrescentar uma entrada NO TOPO da lista (a primeira é a versão atual).
Cada entrada: versao, data, titulo e itens (resumo curto do que foi implementado).
"""
from datetime import date

VERSOES = [
    {
        'versao': '7.3.2',
        'data': date(2026, 12, 17),
        'titulo': 'Anuários',
        'itens': [
            'Anuários da Secção de Formação e da Secção de Pessoal, para qualquer ano.',
            'Informação em falta assinalada a amarelo.',
            'Impressão e exportação para Word.',
        ],
    },
    {
        'versao': '7.3.1',
        'data': date(2026, 12, 15),
        'titulo': 'Nova marcação de férias no calendário',
        'itens': [
            'Marcação de férias no calendário, em substituição dos formulários manuais.',
            'Período e dias úteis mostrados ao passar o rato.',
            'Aviso da ordem de marcação e de períodos do mesmo tipo juntos.',
            'Ações do talão (editar, apagar, imprimir) ao clicar num período marcado.',
        ],
    },
    {
        'versao': '7.3',
        'data': date(2026, 12, 15),
        'titulo': 'Novo sistema de Guias de Marcha',
        'itens': [
            'Pedidos de Guia de Marcha na Área Individual, enviados à Secretaria de Comando e acompanhados até à emissão da guia.',
            'Emissão das guias pela Secretaria de Comando a partir dos pedidos, com o pessoal, as indicações e os assinantes.',
            'Pedidos de anulação, aceites ou recusados pela Secretaria de Comando.',
            'Avisos no cabeçalho quando a guia é emitida, o pedido é anulado ou a anulação é recusada.',
            'Pedido de autorização para utilização de Viatura Própria (VP), com indicação do pessoal transportado.',
            'Requisições de Transporte e Relações de Guias de Marcha integradas no novo sistema.',
            'Gestão de destinos, distâncias, assinantes e opções das guias.',
            'Consulta das guias pelas secretarias das subunidades; as guias antigas ficam disponíveis apenas para consulta.',
        ],
    },
    {
        'versao': '7.2',
        'data': date(2026, 12, 13),
        'titulo': 'Parque Informático: nova interface, manutenção, tickets e dashboard da SCSI',
        'itens': [
            'Parque Informático, distribuição, guias de entrega e locais com a nova interface.',
            'Planos de manutenção periódica por equipamento, com alertas de manutenção em atraso e a vencer.',
            'Registo das execuções dos planos e das intervenções inopinadas, um a um ou em massa.',
            'Histórico de manutenção de cada equipamento.',
            'Dashboard da SCSI com indicadores e gráficos do parque informático.',
            'Ticket Informática: pedidos de apoio do pessoal, acompanhados passo a passo até à resolução.',
            'Gestão dos tickets pela SCSI, com atribuição, mensagens, notas internas e intervenções no equipamento.',
        ],
    },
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
    {
        'versao': '7.0',
        'data': date(2026, 12, 1),
        'titulo': 'Nova interface e novo nome: GesRUD',
        'itens': [
            'Interface redesenhada em toda a aplicação, com novo menu e novas páginas de impressão.',
            'Plano Geral de Manutenção da Unidade: planeamento, programação e execução.',
            'PASSAR: serviço diário, expediente, limpezas e gastos mensais.',
            'Lista telefónica da Unidade.',
            'Páginas da SOIS refeitas: credenciações, parqueamento, cartões, material e correspondência.',
            'Previsão de escalas de serviço, com trocas.',
            'Pedidos de autorização na área individual.',
            'Nova gestão de formandos, com importação, requisições e cartões.',
            'Gabinete de Apoio ao Comandante e lista nominal do QOP.',
        ],
    },
    {
        'versao': '6.1',
        'data': date(2026, 5, 28),
        'titulo': 'Reuniões de comando, parque informático e novo QOP',
        'itens': [
            'Parque informático refeito, com guias de entrega.',
            'Nomeação de pessoal, alterações individuais e controlo de atavio.',
            'Reuniões de comando, com agenda, atas e atividades pendentes.',
            'Nova gestão contratual dos militares.',
            'Gestão de eventos e tarefas.',
            'QOP refeito, com administração, atribuição e análise.',
            'Horário dos civis.',
        ],
    },
    {
        'versao': '6.0.5',
        'data': date(2025, 12, 9),
        'titulo': 'Gestão de alojamento',
        'itens': [
            'Edifícios, pisos, dependências e recursos.',
            'Atribuição de alojamento, com privilégios de acesso por edifício.',
            'Relatório e consulta rápida do alojamento.',
            'Ordens de trabalho por dependência.',
        ],
    },
    {
        'versao': '6.0.4',
        'data': date(2025, 11, 28),
        'titulo': 'Registo de escalas e guias da formação',
        'itens': [
            'Registo de escalas de serviço, com controlo de efetivo e inopinado.',
            'Previsão de escalas em PDF.',
            'Guias de marcha externas da Secção de Formação, com fecho e histórico.',
            'Estatuto de trabalhador-estudante, com disciplinas e dias atribuídos.',
        ],
    },
    {
        'versao': '6.0.3',
        'data': date(2025, 8, 21),
        'titulo': 'Pesquisa geral e atualização técnica',
        'itens': [
            'Listas de situações diárias nas secretarias e na Secção de Pessoal.',
            'Pesquisa geral de pessoas.',
            'Impressão de guias de marcha na área individual, secretarias e Secção Financeira.',
            'Atualização para Python 3.13 e Django 5.2.',
        ],
    },
    {
        'versao': '6.0.2',
        'data': date(2025, 3, 28),
        'titulo': 'Dashboard do comandante e relação de guias de marcha',
        'itens': [
            'Dashboard do comandante.',
            'Relação de guias de marcha internas, com impressão.',
            'Consulta e gestão de artigos na área de documentação.',
            'Pedidos de avaliação na gestão contratual.',
        ],
    },
    {
        'versao': '6.0.1',
        'data': date(2025, 2, 13),
        'titulo': 'Escalas de serviço e medalhas',
        'itens': [
            'Aprovação, conclusão e cancelamento de requisições.',
            'Dashboards das secretarias.',
            'Nova gestão de escalas de serviço, com escalados, dispensas e livro de escalas.',
            'Controlo de medalhas MCE e aniversários mensais.',
        ],
    },
    {
        'versao': '6.0',
        'data': date(2024, 10, 26),
        'titulo': 'Requisições de material e depósitos',
        'itens': [
            'Requisições de material pelas entidades requisitantes, com gestão de acessos.',
            'Entradas e saídas do depósito e dos depósitos das entidades.',
            'Guias de marcha externas.',
            'Sinopses internas, externas e manuais.',
        ],
    },
    {
        'versao': '5.1',
        'data': date(2024, 7, 29),
        'titulo': 'Reabastecimento e pedidos VAP',
        'itens': [
            'Consulta e impressão do planeamento anual de férias.',
            'Secção Logística: material, entradas, saídas e depósito.',
            'Pedidos VAP nas guias de marcha, com distâncias e valor por quilómetro.',
            'Qualificações das praças do quadro permanente.',
        ],
    },
    {
        'versao': '5.0',
        'data': date(2024, 3, 14),
        'titulo': 'Justiça e disciplina, cadeia de comando e nome GesRU',
        'itens': [
            'Páginas de parqueamento da SOIS refeitas.',
            'Louvores e condecorações na área de justiça e disciplina.',
            'Cadeia de comando e gestão de ausências na página inicial.',
            'A aplicação passa de GesRHU a GesRU.',
        ],
    },
    {
        'versao': '4.2',
        'data': date(2023, 5, 26),
        'titulo': 'Cartões de acesso e estado de alerta',
        'itens': [
            'Pedidos de cartões de acesso magnético.',
            'Estado de alerta na página inicial.',
            'Escalas de serviço no Infoboard.',
        ],
    },
    {
        'versao': '4.1',
        'data': date(2022, 6, 2),
        'titulo': 'Requerimentos, cursos e material da SOIS',
        'itens': [
            'Registo de requerimentos.',
            'Oferecimento para cursos e formações, com prioridade e despacho.',
            'Alertas da aplicação.',
            'Material da SOIS: requisição e entrega.',
            'Verificação de louvores.',
        ],
    },
    {
        'versao': '4.0',
        'data': date(2022, 1, 17),
        'titulo': 'Condecorações, credenciações e funções',
        'itens': [
            'Registo de medalhas e condecorações.',
            'Credenciações de segurança.',
            'Histórico de funções e formação académica.',
        ],
    },
    {
        'versao': '3.2',
        'data': date(2021, 12, 23),
        'titulo': 'Gestão de formandos e parqueamento',
        'itens': [
            'Ementa no Infoboard.',
            'Dispensas de serviço.',
            'Pedidos de parqueamento, com registo de infrações.',
            'Formandos: perfis, classificações, diplomas e certificados.',
        ],
    },
    {
        'versao': '3.1',
        'data': date(2021, 5, 7),
        'titulo': 'Formação, parque informático e SOIS',
        'itens': [
            'Oferta formativa, plano de formação, formadores e formação em curso.',
            'Certificações do pessoal.',
            'Registo de correspondência da SOIS.',
            'Material informático e sua distribuição.',
            'Código de barras individual e material atribuído.',
        ],
    },
    {
        'versao': '3.0',
        'data': date(2021, 2, 17),
        'titulo': 'Guias de marcha',
        'itens': [
            'Guias de marcha individuais e coletivas.',
            'Requisições de transporte.',
            'Novos limites para o planeamento de férias.',
        ],
    },
    {
        'versao': '2.3',
        'data': date(2020, 12, 23),
        'titulo': 'Acompanhamento COVID-19, alojamento e atas',
        'itens': [
            'PAMEEX nas situações diárias.',
            'Aprovação e controlo dos períodos de férias.',
            'Registo e acompanhamento de casos COVID-19.',
            'Numeração de camas e atribuição de alojamento.',
            'Atas das reuniões de comando.',
        ],
    },
    {
        'versao': '2.2',
        'data': date(2020, 4, 20),
        'titulo': 'Painel COVID-19',
        'itens': [
            'Impedimentos por função e cargo.',
            'Alimentação a dinheiro.',
            'Painel COVID-19: efetivos, ocupações, meios e material.',
            'Controlo de faltas dos civis e gastos mensais de impressão.',
        ],
    },
    {
        'versao': '2.1',
        'data': date(2020, 3, 15),
        'titulo': 'Gestão de efetivos',
        'itens': [
            'Dias de mérito e dispensas.',
            'Registo das PAF.',
            'Gestão contratual e lembretes.',
            'Serviço externo e escalas PAMEEX.',
            'Pauta de chamada e MDU.',
        ],
    },
    {
        'versao': '2.0',
        'data': date(2020, 2, 2),
        'titulo': 'Escalas de serviço e previsão de efetivo',
        'itens': [
            'Períodos para marcação de férias.',
            'Escalas de serviço interno, com impressão do pessoal escalado.',
            'Previsão de efetivo por férias e serviço.',
            'Área de pesquisas.',
        ],
    },
    {
        'versao': '1.5',
        'data': date(2019, 11, 10),
        'titulo': 'Infoboard e QOP',
        'itens': [
            'QOP com módulo próprio.',
            'Infoboard com notícias, fotografias, serviços e aniversários.',
        ],
    },
    {
        'versao': '1.4',
        'data': date(2019, 10, 25),
        'titulo': 'Licenças e férias',
        'itens': [
            'Marcação e controlo anual de férias e outras licenças.',
            'Diligências, convalescenças e outras situações individuais.',
            'Mapa diário de situações.',
            'Marcação de refeições semanal e coletiva.',
        ],
    },
    {
        'versao': '1.3',
        'data': date(2019, 8, 28),
        'titulo': 'Consultas do comando e auditoria',
        'itens': [
            'Área do comando, com mapas de situação das praças.',
            'Auditoria das alterações feitas na aplicação.',
        ],
    },
    {
        'versao': '1.2',
        'data': date(2019, 7, 31),
        'titulo': 'Alargamento às restantes subunidades e secções',
        'itens': [
            'Gestão de pessoal e situações diárias nas secretarias das restantes subunidades.',
            'Áreas da Secção de Pessoal e da Secção de Formação.',
            'Área individual reorganizada, com perfil e marcação de refeições.',
        ],
    },
    {
        'versao': '1.1',
        'data': date(2019, 7, 20),
        'titulo': 'Situações diárias do pessoal',
        'itens': [
            'Mapa de presentes, ausentes e indisponíveis, a começar pela CCS.',
            'Registo de licenças e de cursos ou estágios.',
            'Carreira, cursos e qualificações de cada pessoa.',
        ],
    },
    {
        'versao': '1',
        'data': date(2019, 7, 15),
        'titulo': 'Implementação do sistema de marcação individual de refeições',
        'itens': [],
    },
]

VERSAO_ATUAL = next(v['versao'] for v in VERSOES if 'versao' in v)
