"""Contagens do relatório semanal, sem consultas durante a renderização."""

from collections import Counter, defaultdict

from django.db.models import Q

from modulos.pessoas.vinculadas.models import FormandosFormacaoEmCurso, FormandosPerfil


CATEGORIAS = {'ofi': 'Oficial', 'sar': 'Sargento', 'pracas': 'Praça', 'civis': 'Civil'}
CAMPOS_CONTAGEM = tuple(
    f'{categoria}_{sexo}_{origem}' for categoria in CATEGORIAS
    for origem in ('rtm', 'ext') for sexo in ('mas', 'fem')
)
CAMPOS_FORMANDO = (
    'formacao_em_curso_id', 'user_id', 'aumento_abate',
    'user__pessoa_vinculada__genero__abreviatura',
    'user__pessoa_vinculada_identificacao__categoria_militar__extenso',
    'user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral',
    'user_nao_vinculado__genero__abreviatura',
    'user_nao_vinculado__categoria_militar__extenso',
)


def contar_formandos(formandos, perfis):
    """Mantém as regras do template anterior, incluindo perfis repetidos/nulos."""
    perfis_por_user = defaultdict(Counter)
    for perfil in perfis:
        contagem = perfis_por_user[perfil['user_id']]
        contagem['rtm' if perfil['ueo__abreviatura'] == 'RTm' else 'ext'] += 1
        contagem['tpo'] += perfil['tpo'] == True
        contagem['cfs'] += perfil['cfs'] == True

    por_formacao = defaultdict(Counter)
    for formando in formandos:
        if formando['aumento_abate'] not in ('', 'Aumento'):
            continue
        contagem = por_formacao[formando['formacao_em_curso_id']]
        contagem['total'] += 1
        perfil = perfis_por_user[formando['user_id']]
        contagem['tpo'] += perfil['tpo']
        contagem['cfs'] += perfil['cfs']
        genero = formando['user__pessoa_vinculada__genero__abreviatura']
        categoria = formando['user__pessoa_vinculada_identificacao__categoria_militar__extenso']
        civil = formando['user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral'] == 'Civil'
        genero_externo = formando['user_nao_vinculado__genero__abreviatura']
        categoria_externa = formando['user_nao_vinculado__categoria_militar__extenso']
        for chave, nome in CATEGORIAS.items():
            for sexo, abreviatura in (('mas', 'M'), ('fem', 'F')):
                if genero == abreviatura and (civil if chave == 'civis' else categoria == nome):
                    for origem in ('rtm', 'ext'):
                        contagem[f'{chave}_{sexo}_{origem}'] += perfil[origem]
                # Compatibilidade: o relatório original conta os homens não
                # vinculados também na coluna F de oficiais e sargentos.
                sexo_externo = 'M' if chave in ('ofi', 'sar') else abreviatura
                if genero_externo == sexo_externo and categoria_externa == nome:
                    contagem[f'{chave}_{sexo}_ext'] += 1
    return por_formacao


def preparar_contagens(em_curso, previstas, hoje):
    ids = {formacao.id for formacao in (*em_curso, *previstas)}
    formandos = list(FormandosFormacaoEmCurso.objects.filter(
        formacao_em_curso_id__in=ids, aumento_abate__in=('', 'Aumento'),
    ).order_by().values(*CAMPOS_FORMANDO))
    users = {formando['user_id'] for formando in formandos}
    filtro_perfis = Q(user_id__in=users - {None})
    if None in users:
        filtro_perfis |= Q(user_id__isnull=True)
    perfis = FormandosPerfil.objects.filter(filtro_perfis).order_by().values(
        'user_id', 'ueo__abreviatura', 'tpo', 'cfs',
    )
    contagens = contar_formandos(formandos, perfis)
    totais = Counter()
    for formacao in em_curso:
        formacao.relatorio = dict(contagens[formacao.id])
        formacao.relatorio_celulas = [
            {'campo': campo, 'valor': contagens[formacao.id][campo]}
            for campo in CAMPOS_CONTAGEM
        ]
        totais.update(formacao.relatorio)
    for formacao in previstas:
        formacao.relatorio = dict(contagens[formacao.id])
        formacao.efetivo_relatorio = (
            contagens[formacao.id]['total'] if formacao.pfa.data_inicio <= hoje
            else formacao.pfa.efetivo_max or 0
        )

    resumo = {}
    for chave, abreviatura in (('ofi', 'ofi'), ('sar', 'sar'), ('pracas', 'pra'), ('civis', 'civ')):
        resumo[f'tot_form_{abreviatura}'] = sum(
            totais[f'{chave}_{sexo}_{origem}']
            for sexo in ('mas', 'fem') for origem in ('rtm', 'ext')
        )
        for sexo in ('mas', 'fem'):
            resumo[f'aloj_{abreviatura}_{sexo}_ext'] = totais[f'{chave}_{sexo}_ext']
        # O JavaScript anterior não preenche alim_civ_ext: mantém o zero.
        resumo[f'alim_{abreviatura}_ext'] = (
            sum(totais[f'{chave}_{sexo}_ext'] for sexo in ('mas', 'fem'))
            if chave != 'civis' else 0
        )
    resumo.update(
        tot_form_tot=totais['total'], tot_tpo=totais['tpo'], tot_cfs=totais['cfs'],
        alojam_form_tot=sum(totais[f'{chave}_{sexo}_ext'] for chave in CATEGORIAS for sexo in ('mas', 'fem')),
        aloj_max=sum(formacao.efetivo_relatorio for formacao in previstas),
    )
    return resumo


def preparar_ferias(ferias, segunda, sexta):
    """Preserva a ordem dos if/elif anteriores, incluindo limites coincidentes."""
    observacoes = []
    semana_completa = False
    for periodo in ferias:
        inicio, fim = periodo.data_inicio, periodo.data_fim
        if (segunda <= inicio <= sexta <= fim
                or inicio <= segunda <= fim <= sexta
                or segunda <= inicio and sexta >= fim):
            observacoes.append(periodo)
        elif segunda >= inicio and sexta <= fim:
            observacoes.append(periodo)
            semana_completa = True
    return observacoes, semana_completa
