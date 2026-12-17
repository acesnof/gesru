"""Leitura da Folha de Matrícula (PDF do Portal Pessoal / SIG).

Para já extrai a secção «c. Louvores»: cada louvor com tipo, entidade, datas, documento (OS),
cativação para medalha e o texto limpo. O texto nunca é reescrito: só se corrigem os espaços
e as quebras que o PDF introduz.

Particularidade do SIG: nos louvores mais antigos o texto está guardado em blocos de 72
caracteres e o PDF junta os blocos com um espaço, o que parte palavras («Segur ança»,
«m ilitar», «a o longo»). Esses espaços aparecem de 73 em 73 posições (a contagem acerta-se
quando o espaço coincide com um espaço verdadeiro). Localizam-se pela posição e só se juntam
as partes quando não formam duas palavras conhecidas.
"""
import difflib
import re
import unicodedata
from datetime import datetime
from io import BytesIO

import pdfplumber

TAMANHO_BLOCO_SIG = 72

# Linhas repetidas no topo/rodapé de cada página e cabeçalhos das secções.
_LINHAS_PAGINA = re.compile(
    r'^(NIM:|FOLHA\b|Quadro Especial:|MINIST[ÉE]RIO DA DEFESA|EX[ÉE]RCITO PORTUGU[ÊE]S|'
    r'[ÚU]ltima sincroniza|Processado pela aplica|P[áa]g\. ?\d+ de \d+|Sem Dados em SIG)',
    re.IGNORECASE,
)
_SECCAO = re.compile(r'^(?:[a-z]|\d{1,2})\. +\S')
_SECCAO_LOUVORES = re.compile(r'^c\. +Louvores\b', re.IGNORECASE)

_RE_TIPO = re.compile(
    r'^Tipo:\s*(?P<tipo>.*?)\s+Entidade:\s*(?P<entidade>.*?)\s+Data Publica\S*:\s*(?P<data>\d{2}-\d{2}-\d{4})?\s*$'
)
_RE_DOCUMENTO = re.compile(r'^Documento:\s*(?P<documento>.*?)\s*(?:Data Homologa\S*:\s*(?P<data>\d{2}-\d{2}-\d{4})?)?\s*$')
_RE_TEXTO = re.compile(
    r'^Texto:\s*(?:Cativa\S* para Medalha:\s*(?P<cativacao>\S*))?\s*(?:Relevante SAMMFA:\s*(?P<sammfa>\S*))?\s*$'
)

# Modelo «Ficha Pessoal» (SIG): secção «b. Louvores» com uma tabela por louvor.
_FP_SECCAO_LOUVORES = re.compile(r'^[a-z]\. +Louvores\s*$', re.IGNORECASE)
_FP_CABECALHO_LOUVOR = re.compile(r'^Data\s+Entidade\s+Rel\.', re.IGNORECASE)
_FP_INICIO_LOUVOR = re.compile(r'^(?P<data>\d{2}\.\d{2}\.\d{4})\s+(?P<entidade>.*?)(?P<marcas>(?:\s+X)*)\s*$')
_FP_LINHAS_PAGINA = re.compile(
    r'^(Reservado|EX[ÉE]RCITO FOLHA DE MATR[IÍ]CULA|\d{2}\.\d{2}\.\d{4} P[áa]gina \d+ de \d+)$', re.IGNORECASE
)
_FP_SECCAO_ROMANA = re.compile(r'^[IVXL]+ +[A-ZÁÉÍÓÚÂÊÔÃÕÇ]{3,}')
# Ordem de serviço citada no texto: «(OS n.º 192 do RTm de 11Out16)», «ORDEM DE SERVIÇO N.º 168/RTm/13-09-2019».
_OS_NO_TEXTO = re.compile(
    r'(?:\bOS\b|\bO\.S\.|(?i:ordem\s+de\s+servi[çc]o))\s*'
    r'(?i:n\s*\.?\s*[ºo°]\s*\.?|nr\.?|n\.)?\s*\d+[^()"\n]{0,80}'
)

_PALAVRA = re.compile(r'[^\W_]+(?:º|ª)?', re.UNICODE)
# Palavras coladas no original («dePesquisa», «paraSharepoint»): não servem de dicionário.
_COLADA = re.compile(r'[a-zà-ÿ][A-ZÀ-Þ]')
_PONTUACAO_FINAL = set(',.;:!?)')

# Palavras curtas comuns: ajudam a decidir quando o próprio documento não as contém.
_PALAVRAS_BASE = set('''
a o e é à às ao aos as os um uma uns umas de da do das dos em na no nas nos num numa por pela pelo
pelas pelos para com sem sob sobre entre que se si lhe lhes me te nos vos já não mais mas ou nem
como quando onde também muito sua seu suas seus sua ser foi era são está estão tem têm sempre
'''.split())


class FolhaMatriculaErro(Exception):
    """Erro de leitura da Folha de Matrícula, com mensagem para o utilizador."""


# ---------------------------------------------------------------------------
# Leitura do PDF
# ---------------------------------------------------------------------------

def ler_linhas_pdf(conteudo):
    """Linhas de texto de todas as páginas, pela ordem do documento."""
    if not conteudo or not conteudo[:1024].lstrip().startswith(b'%PDF'):
        raise FolhaMatriculaErro('O ficheiro escolhido não é um PDF.')
    try:
        with pdfplumber.open(BytesIO(conteudo)) as pdf:
            linhas = []
            for pagina in pdf.pages:
                linhas.extend((pagina.extract_text() or '').split('\n'))
    except Exception as erro:  # PDF corrompido ou protegido
        raise FolhaMatriculaErro('Não foi possível ler o PDF ({}).'.format(erro.__class__.__name__))
    return [_normalizar_linha(linha) for linha in linhas]


def _normalizar_linha(linha):
    linha = unicodedata.normalize('NFC', linha or '')
    linha = linha.replace('­', '')  # hífen condicional
    linha = re.sub(r'[  -​  　\t]', ' ', linha)
    linha = ''.join(c for c in linha if c == ' ' or unicodedata.category(c)[0] != 'C')
    return re.sub(r' {2,}', ' ', linha).strip()


def nim_da_folha(linhas):
    for linha in linhas:
        encontrado = re.match(r'^NIM:\s*(\d+)', linha)
        if encontrado:
            return encontrado.group(1)
    return ''


def nims_iguais(nim_a, nim_b):
    return bool(nim_a) and bool(nim_b) and nim_a.lstrip('0') == str(nim_b).strip().lstrip('0')


# ---------------------------------------------------------------------------
# Secção «c. Louvores»
# ---------------------------------------------------------------------------

def linhas_seccao_louvores(linhas):
    """Linhas da secção c. Louvores, sem cabeçalhos e rodapés de página."""
    resultado = []
    dentro = False
    for linha in linhas:
        if _SECCAO_LOUVORES.match(linha):
            dentro = True
            continue
        if not dentro or not linha:
            continue
        if _SECCAO.match(linha):
            break
        if _LINHAS_PAGINA.match(linha):
            continue
        resultado.append(linha)
    return resultado


def extrair_louvores(linhas, vocabulario_extra=None):
    """Lista de louvores (dicionários) com o texto limpo, em qualquer dos dois modelos de PDF.

    `vocabulario_extra`: palavras conhecidas (p. ex. dos louvores já gravados), para decidir
    melhor se um espaço de corte separa duas palavras verdadeiras.
    """
    modelo = modelo_documento(linhas)
    blocos = _blocos_ficha_pessoal(linhas) if modelo == MODELO_FICHA_PESSOAL else _blocos_folha_matricula(linhas)

    vocabulario = _vocabulario_documento(blocos) | set(vocabulario_extra or ())
    for numero, bloco in enumerate(blocos, start=1):
        original = juntar_linhas(bloco.pop('linhas'))
        texto, correcoes = limpar_texto_sig(original, vocabulario)
        if not bloco['documento']:
            bloco['documento'] = ordem_servico_no_texto(texto)
        bloco.update({'numero': numero, 'texto_original': original, 'texto': texto, 'correcoes': correcoes})
    return blocos


MODELO_FOLHA_MATRICULA = 'folha_matricula'
MODELO_FICHA_PESSOAL = 'ficha_pessoal'
NOMES_MODELO = {
    MODELO_FOLHA_MATRICULA: 'Folha de Matrícula (Portal Pessoal)',
    MODELO_FICHA_PESSOAL: 'Ficha Pessoal (SIG)',
}


def modelo_documento(linhas):
    """Qual dos dois modelos de PDF é: a Folha de Matrícula do Portal Pessoal ou a Ficha Pessoal."""
    if any(_FP_CABECALHO_LOUVOR.match(linha) for linha in linhas):
        return MODELO_FICHA_PESSOAL
    return MODELO_FOLHA_MATRICULA


def _novo_bloco(entidade, data, **extra):
    bloco = {
        'tipo': '', 'entidade_fm': entidade, 'data_publicacao': data, 'documento': '',
        'data_homologacao': None, 'cativacao': '', 'sammfa': '', 'linhas': [],
    }
    bloco.update(extra)
    return bloco


def _blocos_ficha_pessoal(linhas):
    """Ficha Pessoal: «Data Entidade Rel. …» seguido de «07.12.2007 Coronel X X X» e do texto."""
    # A 2.ª linha de cada página repete o NIM e o nome: guarda-se para a ignorar.
    cabecalhos = {linhas[i + 1] for i, linha in enumerate(linhas[:-1]) if re.match(r'^EX[ÉE]RCITO FOLHA DE MATR', linha)}
    blocos = []
    atual = None
    dentro = False
    espera_inicio = False
    for linha in linhas:
        if not dentro:
            dentro = bool(_FP_SECCAO_LOUVORES.match(linha))
            continue
        if not linha or _FP_LINHAS_PAGINA.match(linha) or linha in cabecalhos:
            continue
        if _SECCAO.match(linha) or _FP_SECCAO_ROMANA.match(linha):
            break
        if _FP_CABECALHO_LOUVOR.match(linha):
            espera_inicio = True
            continue
        inicio = _FP_INICIO_LOUVOR.match(linha) if espera_inicio else None
        if inicio:
            espera_inicio = False
            atual = _novo_bloco(inicio.group('entidade').strip(), _data(inicio.group('data')))
            blocos.append(atual)
            continue
        if atual is not None:
            atual['linhas'].append(linha)
    return blocos


def ordem_servico_no_texto(texto):
    """Última ordem de serviço citada no texto (a da publicação na unidade), ou ''."""
    encontradas = list(_OS_NO_TEXTO.finditer(texto or ''))
    if not encontradas:
        return ''
    return encontradas[-1].group().strip().rstrip('.,; ').strip()


def _blocos_folha_matricula(linhas):
    """Folha de Matrícula do Portal Pessoal: «Tipo: … Entidade: … Data Publicação: …»."""
    blocos = []
    atual = None
    for linha in linhas_seccao_louvores(linhas):
        tipo = _RE_TIPO.match(linha)
        if tipo:
            atual = {
                'tipo': tipo.group('tipo').strip(),
                'entidade_fm': tipo.group('entidade').strip(),
                'data_publicacao': _data(tipo.group('data')),
                'documento': '',
                'data_homologacao': None,
                'cativacao': '',
                'sammfa': '',
                'linhas': [],
            }
            blocos.append(atual)
            continue
        if atual is None:
            continue
        if not atual['linhas']:
            documento = _RE_DOCUMENTO.match(linha)
            if documento and not atual['documento']:
                atual['documento'] = documento.group('documento').strip()
                atual['data_homologacao'] = _data(documento.group('data'))
                continue
            texto = _RE_TEXTO.match(linha)
            if texto:
                atual['cativacao'] = (texto.group('cativacao') or '').strip().upper()
                atual['sammfa'] = (texto.group('sammfa') or '').strip().upper()
                continue
        atual['linhas'].append(linha)
    return blocos


def _data(valor):
    if not valor:
        return None
    for formato in ('%d-%m-%Y', '%d.%m.%Y', '%d/%m/%Y'):
        try:
            return datetime.strptime(valor, formato).date()
        except ValueError:
            continue
    return None


# ---------------------------------------------------------------------------
# Limpeza do texto
# ---------------------------------------------------------------------------

def juntar_linhas(linhas):
    """Junta as linhas do PDF: a quebra é um espaço, exceto depois de hífen entre letras."""
    texto = ''
    for linha in linhas:
        if texto and not (texto.endswith('-') and texto[-2:-1].isalpha()):
            texto += ' '
        texto += linha
    return texto


def _vocabulario_documento(blocos):
    """Palavras do documento que não tocam em cortes de bloco (servem de dicionário)."""
    vocabulario = set(_PALAVRAS_BASE)
    for bloco in blocos:
        texto = juntar_linhas(bloco['linhas'])
        suspeitas = set()
        for posicao in _posicoes_corte(texto, lambda _p: 0):
            suspeitas.update(range(posicao - 1, posicao + 2))
        for palavra in _PALAVRA.finditer(texto):
            if _COLADA.search(palavra.group()):
                continue
            if not suspeitas.intersection(range(palavra.start(), palavra.end() + 1)):
                vocabulario.add(palavra.group().casefold())
    return vocabulario


def _posicoes_corte(texto, prefere):
    """Posições dos espaços que podem ser cortes de bloco do SIG (de ~73 em ~73)."""
    posicoes = []
    anterior = -1
    while True:
        esperado = anterior + TAMANHO_BLOCO_SIG + 1
        janela = [esperado, esperado - 1, esperado - 2, esperado + 1, esperado - 3]
        if anterior < 0:  # o primeiro bloco pode ter perdido espaços iniciais ou duplos
            janela = [esperado - 1, esperado, esperado - 2, esperado - 3, esperado - 4, esperado + 1]
        candidatos = [p for p in janela if 0 < p < len(texto) - 1 and texto[p] == ' ']
        if esperado >= len(texto) - 1:
            break
        if not candidatos:
            anterior = esperado - 1
            continue
        # A posição esperada pesa; um espaço vizinho só ganha se partir claramente uma palavra.
        escolhido = max(candidatos, key=lambda p: prefere(p) * 2 - janela.index(p))
        posicoes.append(escolhido)
        anterior = escolhido
    return posicoes


def _palavra_esquerda(texto, posicao):
    inicio = posicao
    while inicio > 0 and (texto[inicio - 1].isalnum() or texto[inicio - 1] in 'ºª'):
        inicio -= 1
    return texto[inicio:posicao]


def _palavra_direita(texto, posicao):
    fim = posicao + 1
    while fim < len(texto) and (texto[fim].isalnum() or texto[fim] in 'ºª'):
        fim += 1
    return texto[posicao + 1:fim]


def _confianca_juntar(texto, posicao, vocabulario):
    """Quão provável é o espaço em `posicao` ter sido inserido pelo SIG.

    2 = junta numa palavra conhecida ou antes de pontuação; 1 = uma das partes não é palavra;
    0 = duas palavras verdadeiras (espaço real).
    """
    seguinte = texto[posicao + 1:posicao + 2]
    if seguinte in _PONTUACAO_FINAL:
        return 2
    if texto[posicao - 1:posicao] == '-' and texto[posicao - 2:posicao - 1].isalpha() and seguinte.isalpha():
        return 2  # «Estado-Maior- General», «técnico- profissional»
    esquerda = _palavra_esquerda(texto, posicao)
    direita = _palavra_direita(texto, posicao)
    if not esquerda or not direita:
        return 0
    if (esquerda + direita).casefold() in vocabulario:
        return 2
    if esquerda.isdigit() and direita[:1].isdigit():  # «3 4º» → «34º»
        return 2
    return 0 if _conhecida(esquerda, vocabulario) and _conhecida(direita, vocabulario) else 1


def _variantes(palavra):
    """Formas próximas (género/número) para reconhecer palavras que só aparecem flexionadas."""
    if len(palavra) < 4:
        return set()
    variantes = {palavra + 's', palavra[:-1], palavra[:-1] + 'o', palavra[:-1] + 'a', palavra + 'es'}
    if palavra.endswith(('as', 'os', 'es')):
        variantes |= {palavra[:-2], palavra[:-2] + 'o', palavra[:-2] + 'a'}
    return variantes


def _conhecida(palavra, vocabulario):
    chave = palavra.casefold()
    return (
        chave in vocabulario
        or bool(_variantes(chave) & vocabulario)
        or palavra.isdigit()
        or bool(_COLADA.search(palavra))  # já vem colada no original: é texto, não um pedaço
        or (len(palavra) >= 2 and palavra.isupper() and palavra.isalpha())  # siglas e nomes em maiúsculas
    )


def _deve_juntar(texto, posicao, vocabulario):
    return _confianca_juntar(texto, posicao, vocabulario) > 0


def limpar_texto_sig(texto, vocabulario=None):
    """(texto limpo, nº de correções). Só mexe em espaços, aspas duplicadas e quebras."""
    vocabulario = vocabulario if vocabulario is not None else set(_PALAVRAS_BASE)
    correcoes = 0

    cortes = _posicoes_corte(texto, lambda p: _confianca_juntar(texto, p, vocabulario))
    juntar = [p for p in cortes if _deve_juntar(texto, p, vocabulario)]
    fortes = sum(1 for p in juntar if _confianca_juntar(texto, p, vocabulario) == 2)
    # Só se trata como texto em blocos com sinais claros: vários cortes que refazem palavras
    # conhecidas e uma parte relevante dos cortes a partir palavras (num texto normal são raros).
    if fortes >= 2 and len(juntar) >= len(cortes) * 0.2:
        for posicao in sorted(juntar, reverse=True):
            texto = texto[:posicao] + texto[posicao + 1:]
        correcoes += len(juntar)

    limpo = texto.replace('""', '"')
    limpo = re.sub(r' +([,.;:!?])(?=\s|$|")', r'\1', limpo)
    limpo = re.sub(r'^"\s+', '"', limpo)
    limpo = re.sub(r'\s+"$', '"', limpo)
    limpo = re.sub(r' {2,}', ' ', limpo).strip()
    correcoes += _diferencas(texto, limpo)
    return limpo, correcoes


def _diferencas(antes, depois):
    if antes == depois:
        return 0
    matcher = difflib.SequenceMatcher(None, antes, depois, autojunk=False)
    return sum(1 for operacao in matcher.get_opcodes() if operacao[0] != 'equal')


def vocabulario_de_textos(textos, minimo=2):
    """Palavras (em minúsculas) que aparecem pelo menos `minimo` vezes nos textos."""
    contagem = {}
    for texto in textos:
        for palavra in _PALAVRA.findall(texto or ''):
            if _COLADA.search(palavra):
                continue
            chave = palavra.casefold()
            contagem[chave] = contagem.get(chave, 0) + 1
    return {palavra for palavra, total in contagem.items() if total >= minimo}


# ---------------------------------------------------------------------------
# Correspondência com o GesRUD
# ---------------------------------------------------------------------------

def _sem_acentos(valor):
    valor = unicodedata.normalize('NFKD', valor or '')
    return ''.join(c for c in valor if not unicodedata.combining(c)).casefold()


def corresponder_entidade(entidade_fm, entidades):
    """EntidadesLouvores correspondente ao posto do Exército («…/Major-general» → Major-General)."""
    partes = [parte.strip() for parte in (entidade_fm or '').split('/') if parte.strip()]
    chave = lambda valor: re.sub(r'[^a-z]', '', _sem_acentos(valor))
    por_nome = {chave(entidade.entidade): entidade for entidade in entidades if entidade.entidade}
    # Entidades com vários cargos («Secretário de Estado da Defesa Nacional / General») também
    # correspondem a cada parte («Almirante/General» → General).
    for entidade in entidades:
        for parte in (entidade.entidade or '').split('/'):
            por_nome.setdefault(chave(parte), entidade)
    for parte in reversed(partes):
        if chave(parte) in por_nome:
            return por_nome[chave(parte)], True
    outros = por_nome.get('outros')
    return outros, False


def chave_ordem_servico(valor):
    """(número, ano) de uma OS: «OS Nº 141/24-07-2020/RI 13» → ('141', '2020')."""
    valor = valor or ''
    numero = re.search(r'(?:N\.?\s*[ºo°]|OS|SERVI[ÇC]O)\s*[:.]?\s*(?:N\.?\s*[ºo°])?\s*(\d+)', valor, re.IGNORECASE)
    if not numero:
        numero = re.search(r'(\d+)', valor)
    anos = re.findall(r'(?<!\d)(19\d{2}|20\d{2})(?!\d)', valor)
    return (numero.group(1).lstrip('0') if numero else ''), (anos[0] if anos else '')


def _texto_comparavel(valor):
    return re.sub(r'[^a-z0-9]', '', _sem_acentos(valor))


def semelhanca_textos(texto_a, texto_b):
    a, b = _texto_comparavel(texto_a), _texto_comparavel(texto_b)
    if not a or not b:
        return 0.0
    matcher = difflib.SequenceMatcher(None, a, b, autojunk=False)
    if matcher.real_quick_ratio() < 0.5:
        return 0.0
    return matcher.ratio()


def avaliar_duplicado(louvor, existentes):
    """Compara um louvor da FM com os já gravados. Devolve estado e o melhor candidato."""
    datas = {louvor.get('data_publicacao'), louvor.get('data_homologacao')} - {None}
    numero, ano = chave_ordem_servico(louvor.get('documento'))
    melhor = None
    for existente in existentes:
        mesma_data = existente.data in datas
        numero_e, ano_e = chave_ordem_servico(existente.ordem_servico)
        mesma_os = bool(numero and numero == numero_e and (not ano or not ano_e or ano == ano_e))
        semelhanca = semelhanca_textos(louvor.get('texto'), existente.texto)
        pontos = semelhanca + (0.25 if mesma_data else 0) + (0.25 if mesma_os else 0)
        if melhor is None or pontos > melhor['pontos']:
            melhor = {
                'pontos': pontos, 'louvor': existente, 'semelhanca': round(semelhanca * 100),
                'mesma_data': mesma_data, 'mesma_os': mesma_os,
            }
    if not melhor:
        return {'estado': 'novo'}
    s = melhor['semelhanca']
    if s >= 85 or (melhor['mesma_data'] and melhor['mesma_os']) or (s >= 60 and (melhor['mesma_data'] or melhor['mesma_os'])):
        melhor['estado'] = 'existe'
    elif s >= 60 or melhor['mesma_data'] or melhor['mesma_os']:
        melhor['estado'] = 'possivel'
    else:
        return {'estado': 'novo'}
    return melhor
