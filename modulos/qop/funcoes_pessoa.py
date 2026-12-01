import re

from django.db.models import Prefetch, Q

from modulos.qop.models import QOPCargoPostoPessoal, QOPReferenciaOrgao

CONECTORES = {
    'a', 'à', 'ao', 'aos', 'as', 'com', 'da', 'das', 'de', 'do', 'dos', 'e',
    'em', 'na', 'nas', 'no', 'nos', 'o', 'os', 'para', 'por',
}
TERMINACOES_FEMININAS = ('a', 'ção', 'são', 'dade', 'gem')


def _referencia_qop_completa(referencia, referencias):
    partes = []
    visitadas = set()
    while referencia and referencia.pk not in visitadas:
        visitadas.add(referencia.pk)
        partes.append(' '.join(parte for parte in (
            f'[{referencia.referencia}]' if referencia.referencia else '',
            referencia.subunidade_orgao or '',
        ) if parte))
        referencia = referencias.get(referencia.referencia_superior_id)
    return '\n'.join(reversed([parte for parte in partes if parte]))


def _referencia_topo(referencia, referencias):
    """Subunidade/órgão de topo (sem superior) da cadeia de referências."""
    visitadas = set()
    while referencia and referencia.referencia_superior_id and referencia.pk not in visitadas:
        visitadas.add(referencia.pk)
        referencia = referencias.get(referencia.referencia_superior_id, referencia)
    return referencia


def cargos_qop_pessoa(pessoa):
    """Cargos de QOP ativos da pessoa (diretos e em acumulação).

    Devolve tuplos (cargo, origem, referencias): «origem» é a atribuição de onde vêm
    a data e a O.S. de início de funções; «referencias» indexa as subunidades por pk.
    """
    atribuicoes = QOPCargoPostoPessoal.objects.filter(pessoa_vinculada=pessoa)
    cargos = list(
        QOPCargoPostoPessoal.objects.filter(qop__ativo=True)
        .filter(Q(pessoa_vinculada=pessoa) | Q(acumulacao__pessoa_vinculada=pessoa))
        .select_related('qop', 'referencia')
        .prefetch_related(Prefetch(
            'acumulacao', queryset=atribuicoes.order_by('numero_ordem', 'pk'),
            to_attr='atribuicoes_da_pessoa',
        ))
        .distinct().order_by('qop__referencia', 'numero_ordem', 'pk')
    )
    referencias = {
        referencia.pk: referencia
        for referencia in QOPReferenciaOrgao.objects.filter(qop_id__in={cargo.qop_id for cargo in cargos})
    }
    resultado = []
    for cargo in cargos:
        if cargo.pessoa_vinculada_id == pessoa.pk:
            origem = cargo
        else:
            # Uma atribuição manual na linha prevalece sobre a acumulação orgânica.
            if cargo.tipo_funcao_organica in ('Primária', 'Em Acumulação'):
                continue
            origens = [origem for origem in cargo.atribuicoes_da_pessoa if origem.qop_id == cargo.qop_id]
            if not origens:
                continue
            origem = origens[0]
        resultado.append((cargo, origem, referencias))
    return resultado


def funcoes_qop_pessoa(pessoa):
    registos = []
    for cargo, origem, referencias in cargos_qop_pessoa(pessoa):
        inicio_funcoes = origem.data_inicio_funcoes.strftime('%d/%m/%Y') if origem.data_inicio_funcoes else ''
        ordem_servico = (origem.os_data_inicio_funcoes or '').strip()
        if ordem_servico:
            inicio_funcoes = f'{inicio_funcoes} (O.S. {ordem_servico})'.strip()
        valores = [
            ('QOP', str(cargo.qop)),
            ('Subunidade/Órgão', _referencia_qop_completa(cargo.referencia, referencias)),
            ('Nº de Ordem', cargo.numero_ordem),
            ('Cargo/Função', cargo.cargo),
            ('Data de início de funções', inicio_funcoes),
        ]
        campos = [{'label': label, 'valor': str(valor), 'url': ''}
                  for label, valor in valores if valor is not None and valor != '']
        registos.append({'titulo': cargo.cargo or 'Função em QOP',
                         'celulas': [str(valor) if valor is not None else '' for _, valor in valores],
                         'linhas': [campos[i:i + 2] for i in range(0, len(campos), 2)]})
    return registos


def _maiuscula_inicial(parte):
    for indice, letra in enumerate(parte):
        if letra.isalpha():
            return parte[:indice] + letra.upper() + parte[indice + 1:]
    return parte


def formatar_titulo(texto):
    """«CENTRO DE GUERRA ELETRÓNICA» -> «Centro de Guerra Eletrónica».

    Cada palavra com maiúscula inicial e conectores (de, do, da, e...) em minúsculas.
    Texto todo em maiúsculas é normalizado; em texto misto mantêm-se siglas (EFM, SEIF).
    """
    texto = ' '.join((texto or '').split())
    tudo_maiusculas = texto.upper() == texto
    palavras = []
    for indice, palavra in enumerate(texto.split(' ')):
        partes = re.split(r'([-/])', palavra)
        formatadas = []
        for parte in partes:
            if parte in ('-', '/') or not parte:
                formatadas.append(parte)
            elif (indice or formatadas) and parte.lower() in CONECTORES:
                formatadas.append(parte.lower())
            elif tudo_maiusculas:
                formatadas.append(_maiuscula_inicial(parte.lower()))
            else:
                formatadas.append(_maiuscula_inicial(parte))
        palavras.append(''.join(formatadas))
    return ' '.join(palavras)


def _conector(nome):
    """«do» ou «da», conforme o género da primeira palavra do nome."""
    primeira = (nome.split() or [''])[0].lower()
    return 'da' if primeira.endswith(TERMINACOES_FEMININAS) else 'do'


def descricoes_funcoes_qop(pessoa):
    """Funções da pessoa em QOP, por extenso, para documentos.

    - N.º de ordem 1: «Comandante do <QOP>».
    - Restantes: «<Cargo> do/da <subunidade de topo>»; se o topo for o Comando,
      usa-se o nome do QOP («2º Comandante do Regimento de Transmissões»).
    """
    descricoes = []
    for cargo, _origem, referencias in cargos_qop_pessoa(pessoa):
        nome_qop = formatar_titulo(cargo.qop.nome)
        if cargo.numero_ordem == 1:
            funcao, unidade = 'Comandante', nome_qop
        else:
            funcao = formatar_titulo(cargo.cargo)
            topo = _referencia_topo(cargo.referencia, referencias)
            unidade = formatar_titulo(topo.subunidade_orgao) if topo and topo.subunidade_orgao else ''
            if not unidade or unidade.lower() == 'comando':
                unidade = nome_qop
        if not funcao:
            continue
        descricao = f'{funcao} {_conector(unidade)} {unidade}' if unidade else funcao
        if descricao not in descricoes:
            descricoes.append(descricao)
    return descricoes
