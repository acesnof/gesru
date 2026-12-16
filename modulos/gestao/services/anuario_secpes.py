"""Anuário da Secção de Pessoal: dados do ano, pré-visualização e exportação para Word.

Segue o modelo «Anuário SecPess 2024»: 2. Quadros Orgânicos de Pessoal, 3. Efetivos Existentes,
4. Relação dos Militares e Civis e respetivas funções a 31Dec, 5. Justiça e Disciplina (louvores, punições,
condecorações), 6. Pessoal Falecido e 7. Movimentos de Pessoal.

O documento é montado como uma lista de blocos (títulos, textos e tabelas) que servem tanto a pré-visualização
como o Word. O que o GesRUD não tem fica assinalado a amarelo (no ecrã, na impressão e no Word).

Fontes:
- Quadros orgânicos: lugares dos QOP contados como no QOP → Resumo (um por grupo de acumulação, sem
  desativados nem «A garantir pelo Encargo Operacional»), por subunidade/órgão de topo.
- Existências: posições do QO ocupadas no GesRUD por pessoas Ativas (como «preenchido» no QOP → Resumo).
- Relação: pessoas Ativas. Para anos anteriores, a situação, posto, categoria, forma de prestação
  de serviço, subunidade, cargo do QOP e função a 31Dec são reconstituídos pelo histórico do GesRUD (auditlog,
  desde 2019); nome e arma/especialidade são os atuais.
- Funções: função (extenso) da pessoa ou o cargo do QOP, mais acumulações do QOP e Nomeações de Pessoal.
- Louvores e condecorações: Justiça e Disciplina e Controlo de Medalhas.
- Falecidos e movimentos: Alterações Individuais.
"""
from datetime import date, datetime, time
from io import BytesIO
import re

from django.db.models import Q
from django.http import HttpResponse
from django.utils import timezone
from django.utils.http import content_disposition_header

from modulos.anos import ANO_INICIO_APLICACAO
from modulos.gestao.models import NomeacaoPessoaAtribuicao
from modulos.gestao.services.anuario_secform import data_anuario, nome_proprio
from modulos.pessoas.vinculadas.models import (
    PessoaVinculadaAlteracoesIndividuais, PessoaVinculadaCarreiraJDLouvores, PessoaVinculadaCondecoracoesMedalhas,
    PessoaVinculadaIdentificacao,
)
from modulos.qop.models import QOP, QOPCargoPostoPessoal


# Cores do modelo
VERDE, CIANO, LILAS, LARANJA, CINZA = '#ccffcc', '#ccffff', '#b1a0c7', '#fcd5b4', '#c0c0c0'
CABECALHO = '#d9d9d9'
AMARELO = '#ffff00'

# Estrutura dos quadros 2 e 3: unidade, QOP, prefixos (subunidade/órgão de topo) de cada linha.
ESTRUTURA = (
    {'unidade': 'RTm', 'grupo': 'EBE', 'qop': '07.02.22', 'documento': 'QO', 'cor': VERDE, 'civis': True,
     'linhas': (('Cmd e EM', ('01', '02')), ('CTGE', ('04',)), ('CCS', ('03',)))},
    {'unidade': 'BTm', 'grupo': 'EOp', 'qop': '09.03.02', 'documento': 'EOp', 'cor': CIANO, 'civis': False,
     'linhas': (('Cmd e Secção Cmd', ('01', '02')), ('CCS', ('03',)), ('CTm', ('04',)), ('CTmAp', ('05',)))},
    {'unidade': 'CompGE', 'grupo': 'EOp', 'qop': '09.02.08', 'documento': 'EOp', 'cor': LILAS, 'civis': False,
     'linhas': (('Cmd e Secção Cmd', ('01',)), ('Pel Apoio', ('02',)), ('Pel GE (Méd)', ('03',)),
                ('Pel GE (Lig)', ('04',)))},
)
CATEGORIAS = ('Of', 'Sarg', 'Pra', 'Civil')
# Nota do QOP «A garantir pelo Encargo Operacional»: o lugar não conta no QO (como no QOP → Resumo).
NOTA_ENCARGO_OPERACIONAL = 9
NOMES_CATEGORIA = {'Of': 'Oficiais', 'Sarg': 'Sargentos', 'Pra': 'Praças', 'Civil': 'Civis'}
FORMAS_QP = {'QP', 'QPCE'}
# Tipos de nomeação que não são funções (não entram na relação de funções).
NOMEACOES_EXCLUIDAS = ('privadas', 'subsídio', 'alimentação', 'condutor', 'tutor', 'o.b.')
# Saídas de QP que são abate aos quadros (e não um simples movimento).
ABATE_QP = re.compile(r'abate|reforma|demiss|rescis|exonera|falec', re.I)
ENTIDADES_LOUVOR = {'PR': 'PR', 'MDN': 'MDN', 'SEDN/GEN': 'SEDN/Gen', 'TGEN': 'TGen', 'MGEN': 'MGen',
                    'BGEN': 'BGen', 'COR': 'Cor', 'TCOR': 'TCor', 'MAJ': 'Maj', 'CAP': 'Cap', 'OUTROS': ''}
CONDECORACOES = (
    ('Serviços Distintos', 'GRAU'), ('Mérito Militar', 'CLASSE'), ('Cruz de São Jorge', 'CLASSE'),
    ('D. Afonso Henriques', 'CLASSE'), ('Comportamento Exemplar', 'GRAU'),
)

AVISO_SEM_FUNCAO = 'Sem função registada no GesRUD'
AVISO_PUNICOES = 'Punições não registadas no GesRUD. Preencher manualmente.'
AVISO_SEM_ALTERACOES = 'Sem Alterações Individuais registadas no GesRUD neste ano. Confirmar.'
AVISO_SEM_OS = 'Sem O.S.'
AVISO_SEM_ENTIDADE = 'Sem entidade'


# ---------------------------------------------------------------- blocos

def cel(texto='', *, falta=False, cor=None, negrito=False, cs=1, rs=1, alinhar='c', sem_borda=False):
    return {'t': '' if texto is None else str(texto), 'falta': falta, 'cor': cor, 'negrito': negrito,
            'cs': cs, 'rs': rs, 'a': alinhar, 'sem_borda': sem_borda}


def titulo(texto, nivel=1):
    """nivel 1: «2. Quadros…»; 2: «a. …»; 3: «(1) …»; 'centro': título centrado de tabela."""
    return {'tipo': 'titulo', 'texto': texto, 'nivel': nivel}


def texto(conteudo, *, falta=False, recuo=1):
    return {'tipo': 'texto', 'texto': conteudo, 'falta': falta, 'recuo': recuo}


def tabela(cabecalho, larguras, linhas, alinhamentos=None, vazio=None, vazio_falta=False):
    """Tabela simples: cabeçalho de texto e linhas de células. Sem linhas, mostra «vazio» ou uma linha em branco."""
    alinhamentos = alinhamentos or ['c'] * len(cabecalho)
    cab = [[cel(c, negrito=True, cor=CABECALHO) for c in cabecalho]]
    if not linhas:
        linhas = [[cel(vazio, falta=vazio_falta, cs=len(cabecalho))]] if vazio else [[cel() for _ in cabecalho]]
    else:
        for linha in linhas:
            for celula, alinhamento in zip(linha, alinhamentos):
                if celula['a'] == 'c':
                    celula['a'] = alinhamento
    return {'tipo': 'tabela', 'larguras': list(larguras), 'cabecalho': cab, 'linhas': linhas}


def contar_faltas(blocos):
    total = 0
    for bloco in blocos:
        if bloco['tipo'] == 'tabela':
            total += sum(1 for linha in bloco['cabecalho'] + bloco['linhas'] for c in linha if c['falta'])
            total += bloco.get('faltas', 0)
        elif bloco.get('falta'):
            total += 1
    return total


# ---------------------------------------------------------------- pessoas

def _categoria(ident):
    situacao = getattr(getattr(ident, 'situacao_geral', None), 'situacao_geral', '')
    if situacao == 'Civil':
        return 'Civil'
    abreviatura = getattr(getattr(ident, 'categoria_militar', None), 'abreviatura', '') or ''
    return abreviatura if abreviatura in CATEGORIAS else ''


def _qualificacao(qualificacao, categoria):
    """Arma (QP) ou área funcional/especialidade (RC/RV) como no anuário."""
    if not qualificacao:
        return '', ''
    arma = getattr(qualificacao.arma_servico, 'abreviatura', '') or ''
    area = getattr(qualificacao.area_funcional, 'abreviatura', '') or ''
    if categoria == 'Of':
        especial = qualificacao.qualificacao_oficial_rc_rv
    elif categoria == 'Sarg':
        especial = qualificacao.qualificacao_sargento_rc_rv
    else:
        especial = qualificacao.qualificacao_praca_rc_rv
    especialidade = (getattr(especial, 'extenso', '') if categoria == 'Pra' else getattr(especial, 'abreviatura', '')) or ''
    if area and especialidade:
        rc = f'{area} ({especialidade})'
    else:
        rc = area or especialidade or getattr(qualificacao.arma_servico, 'extenso', '') or ''
    return arma, rc


def _pessoa(ident):
    user = ident.user
    pessoa = getattr(user, 'pessoa_vinculada', None)
    categoria = _categoria(ident)
    forma = getattr(ident.forma_prestacao_servico, 'abreviatura', '') or ''
    colocacao = getattr(user, 'pessoa_vinculada_colocacao', None)
    funcao = getattr(user, 'pessoa_vinculada_funcao', None)
    arma, rc = _qualificacao(getattr(user, 'pessoa_vinculada_carreira_qualificacao', None), categoria)
    posto_obj = ident.posto_categoria_civil
    return {
        'pv_id': getattr(pessoa, 'pk', None), 'nim': user.username, 'nome': nome_proprio(getattr(pessoa, 'nome', '')),
        'posto': ident.posto_abreviatura, 'categoria': categoria, 'categoria_extenso': getattr(posto_obj, 'extenso', '') or '',
        'qp': forma in FORMAS_QP, 'forma': forma, 'arma': arma, 'rc': rc,
        'subunidade': getattr(getattr(colocacao, 'subunidade', None), 'abreviatura_interna', '') or '',
        'colocacao': colocacao,
        'funcao': (getattr(funcao, 'funcao_extenso', '') or '').strip(),
        '_ordem': (getattr(posto_obj, 'ordem', None) is None, getattr(posto_obj, 'ordem', 0) or 0,
                   ident.codigo_antiguidade_relativa is None, ident.codigo_antiguidade_relativa or 0, user.username),
    }


IDENT_RELACIONADOS = (
    'user__pessoa_vinculada', 'situacao_geral', 'situacao_atual', 'categoria_militar', 'forma_prestacao_servico',
    'posto_categoria_civil', 'user__pessoa_vinculada_colocacao__subunidade', 'user__pessoa_vinculada_funcao',
    'user__pessoa_vinculada_carreira_qualificacao__arma_servico',
    'user__pessoa_vinculada_carreira_qualificacao__area_funcional',
    'user__pessoa_vinculada_carreira_qualificacao__qualificacao_oficial_rc_rv',
    'user__pessoa_vinculada_carreira_qualificacao__qualificacao_sargento_rc_rv',
    'user__pessoa_vinculada_carreira_qualificacao__qualificacao_praca_rc_rv',
)


# ---------------------------------------------------------------- histórico (auditlog)
#
# O auditlog guarda cada alteração como {campo: [antes, depois]}. As entradas antigas guardam o texto do objeto
# relacionado ('Ativo', 'CCS', '0889… - SCh …'); as recentes guardam o id. O valor num instante é o «depois» da
# última alteração até esse instante ou, não havendo, o «antes» da primeira alteração posterior.

DESCONHECIDO = object()


def valores_no_instante(modelo, campos, instante):
    """{(pk, campo): valor em texto} para os objetos com histórico desses campos."""
    from auditlog.models import LogEntry
    from django.contrib.contenttypes.models import ContentType
    import json

    filtro = Q()
    for campo in campos:
        filtro |= Q(changes__icontains=f'"{campo}"')
    antes, depois = {}, {}
    entradas = LogEntry.objects.filter(filtro, content_type=ContentType.objects.get_for_model(modelo),
                                       action__in=(0, 1)).order_by('timestamp', 'pk')
    for pk, momento, alteracoes in entradas.values_list('object_pk', 'timestamp', 'changes'):
        if isinstance(alteracoes, str):
            try:
                alteracoes = json.loads(alteracoes)
            except ValueError:
                continue
        if not isinstance(alteracoes, dict):
            continue
        for campo in campos:
            par = alteracoes.get(campo)
            if not isinstance(par, (list, tuple)) or len(par) != 2:
                continue
            chave = (str(pk), campo)
            if momento <= instante:
                antes[chave] = par[1]
            elif chave not in depois:
                depois[chave] = par[0]
    return {**depois, **antes}


def _normalizar(valor):
    return '/'.join(sorted(p.strip().lower() for p in str(valor).split('/')))


def resolvedor(modelo, *atributos):
    """Converte o valor do auditlog (id ou texto) no objeto; DESCONHECIDO se não o encontrar."""
    objetos = list(modelo.objects.all())
    por_id = {str(o.pk): o for o in objetos}
    por_texto = {}
    for o in objetos:
        for texto_objeto in [str(o)] + [getattr(o, a, '') or '' for a in atributos]:
            if str(texto_objeto).strip():
                por_texto.setdefault(_normalizar(texto_objeto), o)

    def resolver(valor):
        if valor in (None, '', 'None'):
            return None
        valor = str(valor).strip()
        if valor.isdigit():
            return por_id.get(valor, DESCONHECIDO)
        return por_texto.get(_normalizar(valor), DESCONHECIDO)
    return resolver


def _booleano(valor):
    return DESCONHECIDO if valor not in ('True', 'False', 'None', None) else valor == 'True'


def _aplicar(objeto, historico, campo, conversor):
    """Substitui em memória o valor atual do campo pelo do histórico (sem gravar)."""
    if objeto is None or (str(objeto.pk), campo) not in historico:
        return
    valor = conversor(historico[(str(objeto.pk), campo)])
    if valor is not DESCONHECIDO:
        setattr(objeto, campo, valor)


def _reconstituir(identificacoes, instante):
    from modulos.administracao.models import (
        CategoriasMilitares, FormasPrestacaoServico, PostosCategoriasCivis, SituacoesAtuais, Subunidades,
    )
    from modulos.pessoas.vinculadas.models import PessoaVinculadaColocacaoGeral, PessoaVinculadaFuncoes

    campos_ident = {
        'situacao_atual': resolvedor(SituacoesAtuais, 'situacao_atual'),
        'posto_categoria_civil': resolvedor(PostosCategoriasCivis, 'abreviatura', 'extenso'),
        'categoria_militar': resolvedor(CategoriasMilitares, 'abreviatura', 'extenso'),
        'forma_prestacao_servico': resolvedor(FormasPrestacaoServico, 'abreviatura', 'extenso'),
    }
    campos_colocacao = {'subunidade': resolvedor(Subunidades, 'abreviatura_interna', 'abreviatura', 'extenso'),
                        **{c: _booleano for c in ('cmd_seccmd', 'compge_cmd_seccmd', 'compge_pel1', 'compge_pel2',
                                                  'compge_pel3')}}
    hist_ident = valores_no_instante(PessoaVinculadaIdentificacao, campos_ident, instante)
    hist_colocacao = valores_no_instante(PessoaVinculadaColocacaoGeral, campos_colocacao, instante)
    hist_funcao = valores_no_instante(PessoaVinculadaFuncoes, ['funcao_extenso'], instante)
    for ident in identificacoes:
        for campo, conversor in campos_ident.items():
            _aplicar(ident, hist_ident, campo, conversor)
        colocacao = getattr(ident.user, 'pessoa_vinculada_colocacao', None)
        for campo, conversor in campos_colocacao.items():
            _aplicar(colocacao, hist_colocacao, campo, conversor)
        _aplicar(getattr(ident.user, 'pessoa_vinculada_funcao', None), hist_funcao, 'funcao_extenso',
                 lambda v: '' if v in (None, 'None') else v)


def pessoas_na_unidade(instante=None):
    """Pessoas Ativas na unidade. Com instante (anos anteriores), situação, posto, subunidade e função são os
    desse instante, reconstituídos pelo histórico do GesRUD."""
    consulta = PessoaVinculadaIdentificacao.objects.select_related(*IDENT_RELACIONADOS).exclude(
        user__pessoa_vinculada__conta_administrativa=True).exclude(situacao_geral=None)
    if instante is None:
        identificacoes = list(consulta.filter(situacao_atual__situacao_atual='Ativo'))
    else:
        identificacoes = list(consulta)
        _reconstituir(identificacoes, instante)
        identificacoes = [i for i in identificacoes
                          if getattr(i.situacao_atual, 'situacao_atual', '') == 'Ativo']
    pessoas = [_pessoa(ident) for ident in identificacoes]
    pessoas.sort(key=lambda p: p['_ordem'])
    return pessoas


def _pessoas_por_nim(nims):
    consulta = PessoaVinculadaIdentificacao.objects.select_related(*IDENT_RELACIONADOS).filter(user__username__in=nims)
    return {ident.user.username: _pessoa(ident) for ident in consulta}


# ---------------------------------------------------------------- QOP

def _cargos_qop(instante=None):
    """Cargos ocupados, por pessoa: primária primeiro, depois as acumulações. Com instante, a ocupação
    é a desse instante (histórico do GesRUD)."""
    cargos = list(QOPCargoPostoPessoal.objects.select_related(
        'qop', 'referencia__referencia_superior__referencia_superior').order_by('numero_ordem', 'pk'))
    ocupante = {c.pk: c.pessoa_vinculada_id for c in cargos}
    if instante is not None:
        from modulos.pessoas.vinculadas.models import PessoaVinculada
        por_nim = dict(PessoaVinculada.objects.values_list('user__username', 'pk'))
        por_id = {str(pk) for pk in por_nim.values()}

        def pessoa_id(valor):
            if valor in (None, '', 'None'):
                return None
            valor = str(valor).strip()
            if valor.isdigit() and valor in por_id:
                return int(valor)
            return por_nim.get(valor.split(' - ')[0].strip(), DESCONHECIDO)
        historico = valores_no_instante(QOPCargoPostoPessoal, ['pessoa_vinculada'], instante)
        for cargo in cargos:
            chave = (str(cargo.pk), 'pessoa_vinculada')
            if chave in historico:
                valor = pessoa_id(historico[chave])
                if valor is not DESCONHECIDO:
                    ocupante[cargo.pk] = valor
    por_pessoa = {}
    for cargo in cargos:
        if ocupante[cargo.pk]:
            por_pessoa.setdefault(ocupante[cargo.pk], []).append(cargo)
    for cargos in por_pessoa.values():
        cargos.sort(key=lambda c: (c.tipo_funcao_organica == 'Em Acumulação', not c.posicao_primaria))
    return por_pessoa


def _prefixo(cargo):
    return ((getattr(cargo.referencia, 'referencia', '') or '').split('.') or [''])[0]


def _linha_por_cargo(cargo):
    for u, unidade in enumerate(ESTRUTURA):
        if cargo.qop and cargo.qop.referencia == unidade['qop']:
            for l, (_, prefixos) in enumerate(unidade['linhas']):
                if _prefixo(cargo) in prefixos:
                    return u, l
    return None


def _linha_por_colocacao(pessoa):
    """Subunidade de colocação -> linha do quadro (quando a pessoa não ocupa cargo do QOP)."""
    colocacao, sub = pessoa['colocacao'], pessoa['subunidade']
    cmd = bool(getattr(colocacao, 'cmd_seccmd', False))
    if sub == 'CCS':
        return 0, 0 if cmd else 2
    if sub in ('CCS/BTm', 'CTm/BTm', 'CTmAp/BTm'):
        return 1, 0 if cmd else {'CCS/BTm': 1, 'CTm/BTm': 2, 'CTmAp/BTm': 3}[sub]
    if sub == 'CompGE':
        for l, campo in enumerate(('compge_cmd_seccmd', 'compge_pel1', 'compge_pel2', 'compge_pel3')):
            if getattr(colocacao, campo, False):
                return 2, l
    return None


def linha_quadro(pessoa, cargos):
    linha = _linha_por_cargo(cargos[0]) if cargos else None
    return linha or _linha_por_colocacao(pessoa)


def _descricao_cargo(cargo):
    if (cargo.descricao_completa or '').strip():
        return cargo.descricao_completa.strip()
    referencia = cargo.referencia
    # «Comando» sozinho não diz de quê: usa o órgão superior (ex.: Companhia de Comando e Serviços)
    while (referencia and referencia.referencia_superior_id
           and (referencia.subunidade_orgao or '').strip().upper() == 'COMANDO'):
        referencia = referencia.referencia_superior
    orgao = getattr(referencia, 'subunidade_orgao', '') or ''
    if orgao.strip().upper() == 'COMANDO' and cargo.qop and cargo.qop.nome:
        orgao = cargo.qop.nome  # Comando da própria unidade
    orgao = nome_proprio(orgao)
    return ' – '.join(p for p in ((cargo.cargo or '').strip(), orgao) if p)


def _nomeacoes(referencia):
    por_pessoa = {}
    consulta = NomeacaoPessoaAtribuicao.objects.filter(
        pessoa__isnull=False, designacao__isnull=False, data__lte=referencia,
    ).filter(Q(data_fim__isnull=True) | Q(data_fim__gte=referencia)).filter(
        Q(designacao__data_termino__isnull=True) | Q(designacao__data_termino__gt=referencia),
    ).select_related('designacao__tipo').order_by('data', 'pk')
    for atribuicao in consulta:
        tipo = (getattr(atribuicao.designacao.tipo, 'tipo', '') or '').lower()
        if any(palavra in tipo for palavra in NOMEACOES_EXCLUIDAS):
            continue
        designacao = (atribuicao.designacao.designacao or '').strip()
        if designacao:
            por_pessoa.setdefault(atribuicao.pessoa_id, []).append(re.sub(r'^\(\d+\)\s*', '', designacao))
    return por_pessoa


def funcoes(pessoa, cargos, nomeacoes):
    partes = [pessoa['funcao'] or (_descricao_cargo(cargos[0]) if cargos else '')]
    partes += [_descricao_cargo(c) for c in cargos[1:]] + nomeacoes
    vistas, resultado = set(), []
    for parte in partes:
        if parte and parte.lower() not in vistas:
            vistas.add(parte.lower())
            resultado.append(parte)
    return '; '.join(resultado)


# ---------------------------------------------------------------- 2. e 3. Quadros

def _quadro(cabecalho_texto, valores, linha_documento, vazios=None):
    """Tabela colorida dos pontos 2 e 3. valores[u][l] = [Of, Sarg, Pra, Civis]."""
    linhas = [
        [cel(cor=CINZA, cs=2, rs=2), cel(cabecalho_texto, negrito=True, cs=4)],
        [cel('Oficiais'), cel('Sargentos'), cel('Praças'), cel('Civis')],
    ]
    totais = [0, 0, 0, 0]
    for u, unidade in enumerate(ESTRUTURA):
        n = len(unidade['linhas'])
        linhas.append([cel(unidade['grupo'], cor=unidade['cor'], rs=n + 2),
                       cel(unidade['unidade'], cor=unidade['cor'], alinhar='l'),
                       cel(linha_documento(unidade), cor=unidade['cor'], cs=4)])
        soma = [0, 0, 0, 0]
        for l, (nome, _) in enumerate(unidade['linhas']):
            numeros = list(valores[u][l][:3]) + [valores[u][l][3] if unidade['civis'] else 0]
            soma = [a + b for a, b in zip(soma, numeros)]
            linha = [cel(nome)] + [cel(v) for v in numeros[:3]]
            if unidade['civis']:
                linha.append(cel(numeros[3]))
            elif l == 0:
                # Sem civis no quadro: coluna a cinzento até ao total
                linha.append(cel(cor=CINZA, rs=n + 1))
            linhas.append(linha)
        totais = [a + b for a, b in zip(totais, soma)]
        total = [cel('TOTAL', cor=LARANJA, alinhar='r', negrito=True)] + [cel(v, cor=LARANJA, negrito=True) for v in soma[:3]]
        if unidade['civis']:
            total.append(cel(soma[3], cor=LARANJA, negrito=True))
        linhas.append(total)
    quadro = {'tipo': 'tabela', 'larguras': [12, 14, 13, 16, 16, 19], 'cabecalho': linhas[:2], 'linhas': linhas[2:],
              'inteira': True}
    resumo = {'tipo': 'tabela', 'larguras': [12, 14, 13, 16, 16, 19], 'cabecalho': [], 'espaco_antes': True, 'inteira': True,
              'linhas': [
        [cel('RTm - TOTAL', cor=LARANJA, cs=2)] + [cel(v, cor=LARANJA) for v in totais],
        [cel(sem_borda=True, cs=2), cel(sum(totais), negrito=True, cs=4)],
    ]}
    blocos = [quadro, resumo]
    if vazios:
        blocos.insert(1, texto(vazios, falta=True, recuo=0))
    return blocos


def seccao_quadros_organicos():
    qops = {q.referencia: q for q in QOP.objects.all()}
    blocos = [titulo('2. Quadros Orgânicos de Pessoal')]
    for letra, unidade in zip('abc', ESTRUTURA):
        qop = qops.get(unidade['qop'])
        if qop and qop.data_aprovacao:
            blocos.append(texto(f"{letra}. {unidade['unidade']}, QO {unidade['qop']} de {data_anuario(qop.data_aprovacao)};"))
        else:
            blocos.append(texto(f"{letra}. {unidade['unidade']}, QO {unidade['qop']} (sem data de aprovação no GesRUD)",
                                falta=True))
    valores = [[[0, 0, 0, 0] for _ in u['linhas']] for u in ESTRUTURA]
    fora = [0, 0, 0, 0]
    for cargo, categoria in lugares_quadro_organico():
        indice = CATEGORIAS.index(categoria)
        posicao = _linha_por_cargo(cargo)
        if posicao and (indice < 3 or ESTRUTURA[posicao[0]]['civis']):
            valores[posicao[0]][posicao[1]][indice] += 1
        else:
            fora[indice] += 1
    aviso = None
    if any(fora):
        aviso = (f'Lugares do QOP fora das subunidades do anuário (não contados): {fora[0]} Of, {fora[1]} Sarg, '
                 f'{fora[2]} Pra, {fora[3]} Civis. Confirmar.')
    blocos += _quadro('Quadro Orgânico', valores, lambda u: f"{u['documento']} nº {u['qop']}", aviso)
    return blocos


def _garantido_pelo_encargo_operacional(cargo):
    return any(nota.pk == NOTA_ENCARGO_OPERACIONAL
               or (nota.descricao or '').strip().lower().startswith('a garantir pelo encargo operacional')
               for nota in cargo.notas.all())


def lugares_quadro_organico():
    """Lugares do QO com as regras do QOP → Resumo: um lugar por grupo de acumulação (o cargo da posição
    primária ou o de menor nº de ordem), sem cargos desativados nem «A garantir pelo Encargo Operacional»,
    e a categoria dada pelo posto. Devolve [(cargo, 'Of'|'Sarg'|'Pra'|'Civil')]."""
    from modulos.administracao.models import CategoriasMilitares

    categoria_posto = {}
    for categoria in CategoriasMilitares.objects.prefetch_related('postos_categorias_civis'):
        for posto in categoria.postos_categorias_civis.all():
            categoria_posto[posto.pk] = categoria.abreviatura
    cargos = list(QOPCargoPostoPessoal.objects.filter(qop__referencia__in=[u['qop'] for u in ESTRUTURA]).select_related(
        'qop', 'referencia').prefetch_related('acumulacao', 'notas', 'posto__situacao_geral'))
    por_id = {c.pk: c for c in cargos}
    ligados = {c.pk: set() for c in cargos}
    for cargo in cargos:
        for acumulado in cargo.acumulacao.all():
            if acumulado.pk in por_id:
                ligados[cargo.pk].add(acumulado.pk)
                ligados[acumulado.pk].add(cargo.pk)

    def ordem(c):
        return (c.numero_ordem if c.numero_ordem is not None else 999999, c.pk)

    lugares, vistos = [], set()
    for cargo in sorted(cargos, key=ordem):
        if cargo.pk in vistos:
            continue
        grupo, fila = set(), [cargo.pk]
        while fila:
            atual = fila.pop()
            if atual not in grupo:
                grupo.add(atual)
                fila.extend(ligados[atual] - grupo)
        vistos |= grupo
        membros = sorted((por_id[i] for i in grupo), key=ordem)
        principal = ([c for c in membros if c.posicao_primaria] or membros)[0]
        if principal.desativado or _garantido_pelo_encargo_operacional(principal):
            continue
        categoria = None
        for posto in principal.posto.all():
            if posto.situacao_geral and posto.situacao_geral.situacao_geral == 'Civil':
                categoria = 'Civil'
            else:
                categoria = categoria_posto.get(posto.pk)
            if categoria:
                break
        if categoria in CATEGORIAS:
            lugares.append((principal, categoria))
    return lugares


def contar_existencias(lugares, ocupante, ativos):
    """Lugares do QO ocupados por pessoa Ativa (como «preenchido» no QOP → Resumo), por linha e categoria
    do lugar. ocupante: {cargo pk: pessoa vinculada}; ativos: pessoas vinculadas Ativas."""
    valores = [[[0, 0, 0, 0] for _ in u['linhas']] for u in ESTRUTURA]
    for cargo, categoria in lugares:
        indice = CATEGORIAS.index(categoria)
        posicao = _linha_por_cargo(cargo)
        if posicao and ocupante.get(cargo.pk) in ativos and (indice < 3 or ESTRUTURA[posicao[0]]['civis']):
            valores[posicao[0]][posicao[1]][indice] += 1
    return valores


def seccao_existencias(pessoas, cargos_por_pessoa):
    """Existências = posições do QO ocupadas no GesRUD a 31Dec (ano corrente: hoje)."""
    ocupante = {cargo.pk: pv for pv, cargos in cargos_por_pessoa.items() for cargo in cargos}
    ativos = {p['pv_id'] for p in pessoas}
    valores = contar_existencias(lugares_quadro_organico(), ocupante, ativos)
    blocos = [titulo('3. Efetivos Existentes')] + _quadro('Existências', valores, lambda u: '')
    sem_posicao = [p for p in pessoas if not cargos_por_pessoa.get(p['pv_id'])]
    if sem_posicao:
        # Ativos sem posição no QOP: não contam nas existências. Conta uma falta por pessoa.
        blocos.append(texto(f'{len(sem_posicao)} pessoa{"s" if len(sem_posicao) > 1 else ""} '
                            f'Ativa{"s" if len(sem_posicao) > 1 else ""} sem posição atribuída no QOP '
                            '(não contam nas existências):', recuo=0))
        lista = tabela(('NIM', 'POSTO', 'NOME', 'SUBUNIDADE'), (15, 12, 50, 23), [
            [cel(p['nim'], cor=AMARELO), cel(p['posto'], cor=AMARELO), cel(p['nome'], cor=AMARELO, alinhar='l'),
             cel(p['subunidade'] or '—', cor=AMARELO)] for p in sem_posicao])
        lista['faltas'] = len(sem_posicao)
        blocos.append(lista)
    return blocos


# ---------------------------------------------------------------- 4. Relação

def _funcao_cel(texto_funcao):
    return cel(texto_funcao or AVISO_SEM_FUNCAO, falta=not texto_funcao, alinhar='j')


def _campo(valor, aviso):
    return cel(valor or aviso, falta=not valor)


def seccao_relacao(ano, pessoas, cargos_por_pessoa, nomeacoes):
    blocos = [titulo(f'4. Relação dos Militares e Civis e Respetivas Funções, Referidas a {data_anuario(date(ano, 12, 31))}')]

    def funcao(p):
        return funcoes(p, cargos_por_pessoa.get(p['pv_id'], []), nomeacoes.get(p['pv_id'], []))

    def grupo(categoria, qp):
        return [p for p in pessoas if p['categoria'] == categoria and p['qp'] == qp]

    militares = (('Of', 'OFICIAIS'), ('Sarg', 'SARGENTOS'))
    for categoria, nome in militares:
        for qp, sufixo in ((True, 'QP'), (False, 'RV/RC')):
            linhas = [[cel(p['posto']), cel(p['nim']),
                       _campo(p['arma'] if qp else p['rc'], 'Sem arma' if qp else 'Sem especialidade'),
                       cel(p['nome'], alinhar='l'), _funcao_cel(funcao(p))] for p in grupo(categoria, qp)]
            blocos.append(titulo(f'{nome} {"DO " if categoria == "Of" and qp else ""}{sufixo}', 'centro'))
            blocos.append(tabela(('POSTO', 'NIM', 'ARMA', 'NOME', 'FUNÇÃO'), (9, 11, 11, 30, 39), linhas,
                                 ('c', 'c', 'c', 'l', 'j')))

    linhas = [[cel(p['nim']), cel(p['posto']), cel(p['nome'], alinhar='l'), _campo(p['arma'], 'Sem arma')]
              for p in grupo('Pra', True)]
    blocos += [titulo('PRAÇAS QP', 'centro'), tabela(('NIM', 'POSTO', 'NOME', 'A/S'), (14, 12, 50, 24), linhas)]

    linhas = [[cel(p['posto']), cel(p['nim']), _campo(p['rc'], 'Sem especialidade'), cel(p['nome'], alinhar='l'),
               _campo(p['subunidade'], 'Sem subunidade')] for p in grupo('Pra', False)]
    blocos += [titulo('PRAÇAS RV/RC', 'centro'),
               tabela(('POSTO', 'NIM', 'ESPECIALIDADE', 'NOME', 'COMPANHIA'), (9, 11, 21, 44, 15), linhas)]

    civis = [p for p in pessoas if p['categoria'] == 'Civil']
    linhas = [[cel(p['nim']), _campo(p['categoria_extenso'], 'Sem categoria'), cel(p['nome'], alinhar='l'),
               _funcao_cel(funcao(p))] for p in civis]
    blocos += [titulo('FUNCIONÁRIOS CIVIS', 'centro'),
               tabela(('NIM', 'CATEGORIA', 'NOME', 'FUNÇÃO'), (11, 16, 40, 33), linhas, ('c', 'c', 'l', 'l'))]

    sem_categoria = [p for p in pessoas if not p['categoria']]
    if sem_categoria:
        blocos.append(texto('Sem categoria no GesRUD (não incluídos): '
                            + ', '.join(f"{p['nim']} {p['nome']}" for p in sem_categoria), falta=True, recuo=0))
    return blocos


# ---------------------------------------------------------------- 5. Justiça e Disciplina

def _os_louvor(ordem_servico, data):
    ordem_servico = (ordem_servico or '').strip()
    data_txt = data.strftime('%d-%m-%Y') if data else ''
    numero = re.fullmatch(r'(?:O\.?S\.?\s*(?:N\.?\s*[º°]?\s*)?)?(\d+)\s*/\s*(?:\d{2}|RTm)', ordem_servico, re.I)
    if numero and data_txt:
        return f'{numero.group(1)}/RTm/{data_txt}'
    if ordem_servico:
        return ordem_servico if not data_txt or re.search(r'\d{2}-\d{2}-\d{4}', ordem_servico) else f'{ordem_servico} de {data_txt}'
    return ''


def _entidade_louvor(louvor):
    abreviatura = getattr(louvor.entidade, 'abreviatura', '') or ''
    posto = ENTIDADES_LOUVOR.get(abreviatura.upper(), abreviatura)
    if not louvor.louvor_fora_un:
        return 'Cmdt RTm' if abreviatura.upper() == 'COR' else posto
    return ' '.join(p for p in (posto, (louvor.observacoes_fora_un or '').strip()) if p)


def _pessoa_linha(nim, pessoas):
    pessoa = pessoas.get(nim)
    return pessoa or {'nim': nim, 'posto': '', 'nome': '', 'categoria': ''}


def seccao_justica_disciplina(ano):
    blocos = [titulo('5. Justiça e Disciplina'), titulo('a. Relação Nominal de Louvores', 2)]
    louvores = list(PessoaVinculadaCarreiraJDLouvores.objects.filter(data__year=ano).select_related(
        'user', 'entidade').order_by('data', 'pk'))
    medalhas = list(PessoaVinculadaCondecoracoesMedalhas.objects.filter(
        Q(data_rececao__year=ano) | Q(data_rececao__isnull=True, data_imposicao__year=ano),
    ).select_related('user', 'medalha', 'classe').order_by('data_rececao', 'data_imposicao', 'pk'))
    pessoas = _pessoas_por_nim({l.user.username for l in louvores} | {m.user.username for m in medalhas})

    for numero, categoria in enumerate(CATEGORIAS, 1):
        linhas = []
        for louvor in louvores:
            pessoa = _pessoa_linha(louvor.user.username, pessoas)
            if pessoa['categoria'] != categoria:
                continue
            os_txt, entidade = _os_louvor(louvor.ordem_servico, louvor.data), _entidade_louvor(louvor)
            linhas.append([cel(pessoa['nim']), cel(pessoa['posto']), cel(pessoa['nome'], alinhar='l'),
                           _campo(os_txt, AVISO_SEM_OS), _campo(entidade, AVISO_SEM_ENTIDADE)])
        blocos += [titulo(f'({numero}) {NOMES_CATEGORIA[categoria]}', 3),
                   tabela(('NIM', 'POSTO', 'NOME', 'DATA/ DESPACHO / OS', 'ENTIDADE'), (11, 9, 36, 26, 18), linhas,
                          ('c', 'c', 'l', 'l', 'l'))]
    sem_categoria = [l for l in louvores if _pessoa_linha(l.user.username, pessoas)['categoria'] not in CATEGORIAS]
    if sem_categoria:
        blocos.append(texto('Louvores de pessoas sem categoria no GesRUD (não incluídos): '
                            + ', '.join(l.user.username for l in sem_categoria), falta=True))

    blocos += [titulo('b. Relação Nominal de Punições', 2),
               tabela(('NIM', 'POSTO', 'NOME', 'TIPO DE PUNIÇÃO', 'N.º DE DIAS', 'DEVERES INFRINGIDOS', 'ENTIDADE'),
                      (10, 7, 27, 14, 8, 17, 17), [], vazio=AVISO_PUNICOES, vazio_falta=True)]

    blocos.append(titulo('c. Relação Nominal de Condecorações', 2))
    for numero, (nome, coluna) in enumerate(CONDECORACOES, 1):
        linhas = []
        for medalha in medalhas:
            if (getattr(medalha.medalha, 'nome', '') or '').strip() != nome:
                continue
            pessoa = _pessoa_linha(medalha.user.username, pessoas)
            classe = re.sub(r'\s*Classe$', '', getattr(medalha.classe, 'nome', '') or '')
            despacho = (medalha.despacho_nota or '').strip()
            entidade = re.match(r'Despacho\s+(.+?)\s+Nota', despacho, re.I)
            linhas.append([_campo(classe, 'Sem classe'), cel(pessoa['nim']), cel(pessoa['posto']),
                           cel(pessoa['nome'], alinhar='l'),
                           _campo(re.sub(r'^Despacho\s+.+?\s+(?=Nota)', '', despacho), 'Sem despacho'),
                           _campo(entidade.group(1) if entidade else '', AVISO_SEM_ENTIDADE),
                           cel(AVISO_SEM_OS, falta=True)])
        blocos += [titulo(f'({numero}) {nome}', 3),
                   tabela((coluna, 'NIM', 'POSTO', 'NOME', 'DESPACHO', 'ENTIDADE', 'O.S.'), (9, 10, 7, 28, 22, 12, 12),
                          linhas, ('c', 'c', 'c', 'l', 'l', 'c', 'c'))]
    return blocos


# ---------------------------------------------------------------- 6. e 7. Alterações Individuais

def _ler_identificacao(identificacao, formas):
    """'09357324 Furr RC JOAO …' -> (nim, posto, nome)."""
    partes = (identificacao or '').split()
    if not partes:
        return '', '', ''
    nim, posto, resto = partes[0], (partes[1] if len(partes) > 1 else ''), partes[2:]
    if resto and resto[0].upper() in formas:
        resto = resto[1:]
    return nim, posto, nome_proprio(' '.join(resto))


def alteracoes_do_ano(ano):
    alteracoes = list(PessoaVinculadaAlteracoesIndividuais.objects.filter(data__year=ano).select_related('tipo').order_by(
        'data', 'pk'))
    formas = {'QP', 'QPCE', 'RC', 'RCE', 'RV'}
    lidas = [(a,) + _ler_identificacao(a.identificacao, formas) for a in alteracoes]
    pessoas = _pessoas_por_nim({nim for _, nim, _, _ in lidas if nim})
    resultado = []
    for alteracao, nim, posto, nome in lidas:
        pessoa = pessoas.get(nim, {})
        forma = (alteracao.forma_prestacao_servico or pessoa.get('forma') or '').strip().upper()
        categoria = pessoa.get('categoria') or _categoria_por_posto(posto)
        qp = forma in FORMAS_QP
        especialidade = (pessoa.get('arma') if qp else pessoa.get('rc')) or ''
        resultado.append({
            'tipo': getattr(alteracao.tipo, 'nome', '') or '', 'nim': nim, 'posto': posto or pessoa.get('posto', ''),
            'nome': pessoa.get('nome') or nome, 'categoria': categoria, 'qp': qp, 'as': especialidade,
            'motivo': alteracao.motivo or '',
        })
    return resultado


_CATEGORIAS_POSTO = {}


def _categoria_por_posto(posto):
    if not posto:
        return ''
    if not _CATEGORIAS_POSTO:
        from modulos.administracao.models import CategoriasMilitares, PostosCategoriasCivis
        for categoria in CategoriasMilitares.objects.prefetch_related('postos_categorias_civis'):
            for p in categoria.postos_categorias_civis.all():
                _CATEGORIAS_POSTO[(p.abreviatura or '').lower()] = categoria.abreviatura
        for p in PostosCategoriasCivis.objects.filter(situacao_geral__situacao_geral='Civil'):
            _CATEGORIAS_POSTO[(p.abreviatura or '').lower()] = 'Civil'
    return _CATEGORIAS_POSTO.get(posto.lower(), '')


def seccao_falecidos(alteracoes, sem_registos):
    blocos = [titulo('6. Pessoal Falecido')]
    falecidos = [a for a in alteracoes if a['tipo'] == 'Falecidos']
    if falecidos:
        blocos.append(tabela(('NIM', 'POSTO', 'NOME'), (20, 15, 65),
                             [[cel(a['nim']), cel(a['posto']), cel(a['nome'], alinhar='l')] for a in falecidos]))
    elif sem_registos:
        blocos.append(texto(AVISO_SEM_ALTERACOES, falta=True))
    else:
        blocos.append(texto('Nada a referir.'))
    return blocos


def seccao_movimentos(alteracoes, sem_registos):
    blocos = [titulo('7. Movimentos de Pessoal')]
    if sem_registos:
        blocos.append(texto(AVISO_SEM_ALTERACOES, falta=True, recuo=0))
    entradas = [a for a in alteracoes if a['tipo'] == 'Entradas']
    saidas = [a for a in alteracoes if a['tipo'] == 'Saídas']
    partes = (
        ('a. Aumentos (QP)', [a for a in entradas if a['qp']], ('Of', 'Sarg', 'Pra')),
        ('b. Aumentos (RCE/RC)', [a for a in entradas if not a['qp']], ('Of', 'Sarg', 'Pra')),
        ('c. Abate aos QUADROS PERMANENTES (QP)', [a for a in saidas if a['qp'] and ABATE_QP.search(a['motivo'])],
         ('Of', 'Sarg')),
        ('d. Abates/Movimentos (QP)', [a for a in saidas if a['qp'] and not ABATE_QP.search(a['motivo'])],
         ('Of', 'Sarg')),
        ('e. Abates (RC)', [a for a in saidas if not a['qp']], ('Of', 'Sarg', 'Pra')),
    )
    for titulo_parte, lista, categorias in partes:
        blocos.append(titulo(titulo_parte, 2))
        extra = tuple(c for c in CATEGORIAS if c not in categorias and any(a['categoria'] == c for a in lista))
        for numero, categoria in enumerate(categorias + extra, 1):
            linhas = [[cel(a['nim']), cel(a['posto']), cel(a['nome'], alinhar='l'), _campo(a['as'], 'Sem A/S')]
                      for a in lista if a['categoria'] == categoria]
            blocos += [titulo(f'({numero}) {NOMES_CATEGORIA[categoria]}', 3),
                       tabela(('NIM', 'POSTO', 'NOME', 'A/S'), (14, 12, 46, 28), linhas)]
        sem_categoria = [a for a in lista if a['categoria'] not in CATEGORIAS]
        if sem_categoria:
            blocos.append(texto('Sem categoria no GesRUD (não incluídos): '
                                + ', '.join(f"{a['nim']} {a['nome']}" for a in sem_categoria), falta=True))
    return blocos


# ---------------------------------------------------------------- anuário

def anos_disponiveis(ano_atual=None):
    ano_atual = ano_atual or timezone.localdate().year
    return list(range(ano_atual, ANO_INICIO_APLICACAO - 1, -1))


def dados_anuario(ano, hoje=None):
    hoje = hoje or timezone.localdate()
    referencia = date(ano, 12, 31)
    # Anos anteriores: estado a 31Dec reconstituído pelo histórico; ano corrente: estado atual.
    instante = None if ano >= hoje.year else timezone.make_aware(datetime.combine(referencia, time.max))
    pessoas = pessoas_na_unidade(instante)
    cargos = _cargos_qop(instante)
    nomeacoes = _nomeacoes(min(referencia, hoje))
    alteracoes = alteracoes_do_ano(ano)
    sem_registos = not alteracoes
    blocos = (seccao_quadros_organicos()
              + seccao_existencias(pessoas, cargos)
              + seccao_relacao(ano, pessoas, cargos, nomeacoes)
              + seccao_justica_disciplina(ano)
              + seccao_falecidos(alteracoes, sem_registos)
              + seccao_movimentos(alteracoes, sem_registos))
    return {'ano': ano, 'blocos': blocos, 'faltas': contar_faltas(blocos)}


# ---------------------------------------------------------------- Word

CLASSIFICACAO = 'NÃO CLASSIFICADO'
BRASAO = 'img/logos/brasao_rt.png'


def _cabecalho_rodape_word(seccao, largura_util):
    """Cabeçalho (NÃO CLASSIFICADO ao centro, brasão à direita, linha azul) e rodapé (linha azul, nº de página
    à direita, NÃO CLASSIFICADO ao centro), como no modelo."""
    from django.contrib.staticfiles import finders
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor

    def linha_azul(paragrafo, lado):
        p_pr = paragrafo._p.get_or_add_pPr()
        bordas = OxmlElement('w:pBdr')
        borda = OxmlElement(f'w:{lado}')
        for atributo, valor in (('val', 'single'), ('sz', '6'), ('space', '1'), ('color', '1F3FD6')):
            borda.set(qn(f'w:{atributo}'), valor)
        bordas.append(borda)
        p_pr.append(bordas)

    def classificacao(paragrafo):
        paragrafo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = paragrafo.add_run(CLASSIFICACAO)
        run.bold, run.font.size, run.font.color.rgb = True, Pt(11), RGBColor(0xE0, 0, 0)

    cabecalho = seccao.header
    cabecalho.is_linked_to_previous = False
    tabela = cabecalho.add_table(rows=1, cols=3, width=Cm(largura_util))
    for celula, largura in zip(tabela.rows[0].cells, (5.5, 6.0, 5.5)):
        celula.width = Cm(largura)
    classificacao(tabela.cell(0, 1).paragraphs[0])
    brasao = finders.find(BRASAO)
    if brasao:
        p_brasao = tabela.cell(0, 2).paragraphs[0]
        p_brasao.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_brasao.add_run().add_picture(brasao, height=Cm(1.3))
    from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
    tabela.cell(0, 1).vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    linha = cabecalho.paragraphs[0]  # parágrafo vazio que o Word exige no fim do cabeçalho
    linha_azul(linha, 'bottom')
    linha.paragraph_format.space_after = Pt(0)
    # A tabela fica antes do parágrafo da linha
    linha._p.addprevious(tabela._tbl)

    rodape = seccao.footer
    rodape.is_linked_to_previous = False
    numero = rodape.paragraphs[0]
    linha_azul(numero, 'top')
    numero.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    campo = OxmlElement('w:fldSimple')
    campo.set(qn('w:instr'), 'PAGE')
    run = OxmlElement('w:r')
    texto_run = OxmlElement('w:t')
    texto_run.text = '1'
    run.append(texto_run)
    campo.append(run)
    numero._p.append(campo)
    classificacao(rodape.add_paragraph())


def exportar_word(anuario):
    from docx import Document
    from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT, WD_ROW_HEIGHT_RULE
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt

    documento = Document()
    seccao = documento.sections[0]
    seccao.page_width, seccao.page_height = Cm(21), Cm(29.7)
    seccao.left_margin, seccao.right_margin = Cm(2), Cm(1.8)
    seccao.top_margin, seccao.bottom_margin = Cm(2.6), Cm(2.0)
    seccao.header_distance, seccao.footer_distance = Cm(0.6), Cm(0.6)
    largura_util = 17.0
    normal = documento.styles['Normal']
    normal.font.name, normal.font.size = 'Arial', Pt(11)
    normal.element.rPr.rFonts.set(qn('w:eastAsia'), 'Arial')
    normal.paragraph_format.space_before = normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.line_spacing = 1.0
    _cabecalho_rodape_word(seccao, largura_util)

    alinhamentos = {'l': WD_ALIGN_PARAGRAPH.LEFT, 'c': WD_ALIGN_PARAGRAPH.CENTER, 'r': WD_ALIGN_PARAGRAPH.RIGHT,
                    'j': WD_ALIGN_PARAGRAPH.JUSTIFY}
    recuos = {1: 0.0, 2: 1.0, 3: 2.0}

    def paragrafo(conteudo, *, negrito=False, alinhamento=None, recuo=0.0, antes=0, depois=0, falta=False, tamanho=None):
        p = documento.add_paragraph()
        p.alignment = alinhamento
        p.paragraph_format.left_indent = Cm(recuo)
        p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(antes), Pt(depois)
        run = p.add_run(conteudo)
        run.bold = negrito
        if tamanho:
            run.font.size = Pt(tamanho)
        if falta:
            run.font.highlight_color = WD_COLOR_INDEX.YELLOW
        return p

    def sombrear(celula, cor):
        shd = OxmlElement('w:shd')
        shd.set(qn('w:val'), 'clear')
        shd.set(qn('w:color'), 'auto')
        shd.set(qn('w:fill'), cor.lstrip('#').upper())
        celula._tc.get_or_add_tcPr().append(shd)

    def sem_bordas(celula):
        bordas = OxmlElement('w:tcBorders')
        for lado in ('top', 'left', 'bottom', 'right'):
            elemento = OxmlElement(f'w:{lado}')
            elemento.set(qn('w:val'), 'nil')
            bordas.append(elemento)
        celula._tc.get_or_add_tcPr().append(bordas)

    def tabela_word(bloco):
        linhas = bloco['cabecalho'] + bloco['linhas']
        colunas = len(bloco['larguras'])
        t = documento.add_table(rows=len(linhas), cols=colunas)
        t.style = 'Table Grid'
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        larguras = [Cm(largura_util * l / sum(bloco['larguras'])) for l in bloco['larguras']]
        ocupadas = set()
        for r, linha in enumerate(linhas):
            row = t.rows[r]
            row.height, row.height_rule = Cm(0.55), WD_ROW_HEIGHT_RULE.AT_LEAST
            nao_partir = OxmlElement('w:cantSplit')  # uma linha nunca fica dividida entre páginas
            row._tr.get_or_add_trPr().append(nao_partir)
            for c, largura in enumerate(larguras):
                row.cells[c].width = largura
            c = 0
            for dados in linha:
                while (r, c) in ocupadas:
                    c += 1
                if c >= colunas:
                    break
                fim_r, fim_c = r + dados['rs'] - 1, min(c + dados['cs'] - 1, colunas - 1)
                celula = t.cell(r, c)
                if (fim_r, fim_c) != (r, c):
                    celula = celula.merge(t.cell(fim_r, fim_c))
                for rr in range(r, fim_r + 1):
                    for cc in range(c, fim_c + 1):
                        ocupadas.add((rr, cc))
                celula.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                p = celula.paragraphs[0]
                p.alignment = alinhamentos.get(dados['a'], WD_ALIGN_PARAGRAPH.CENTER)
                if dados['t']:
                    run = p.add_run(dados['t'])
                    run.bold = dados['negrito']
                    run.font.size = Pt(10)
                if dados['falta']:
                    sombrear(celula, '#ffff00')
                elif dados['cor']:
                    sombrear(celula, dados['cor'])
                if dados['sem_borda']:
                    sem_bordas(celula)
                c = fim_c + 1
        for r in range(len(bloco['cabecalho'])):
            tr_pr = t.rows[r]._tr.get_or_add_trPr()
            repetir = OxmlElement('w:tblHeader')
            repetir.set(qn('w:val'), 'true')
            tr_pr.append(repetir)

    anterior = None
    for bloco in anuario['blocos']:
        if bloco['tipo'] == 'titulo':
            if bloco['nivel'] == 'centro':
                paragrafo(bloco['texto'], negrito=True, alinhamento=WD_ALIGN_PARAGRAPH.CENTER, antes=12, depois=4)
            elif bloco['nivel'] == 1:
                paragrafo(bloco['texto'], negrito=True, antes=14, depois=6, tamanho=12)
            else:
                paragrafo(bloco['texto'], recuo=recuos[bloco['nivel']], antes=8, depois=4, tamanho=12)
        elif bloco['tipo'] == 'texto':
            # Texto a seguir a uma tabela fica afastado dela
            paragrafo(bloco['texto'], recuo=float(bloco['recuo']), alinhamento=WD_ALIGN_PARAGRAPH.JUSTIFY,
                      antes=12 if anterior == 'tabela' else 3, depois=4, falta=bloco['falta'])
        else:
            if bloco.get('espaco_antes'):
                paragrafo('')
            tabela_word(bloco)
        anterior = bloco['tipo']

    stream = BytesIO()
    documento.save(stream)
    resposta = HttpResponse(stream.getvalue(), content_type=(
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document'))
    resposta['Content-Disposition'] = content_disposition_header(True, f"ANUÁRIO {anuario['ano']} SecPess.docx")
    return resposta
