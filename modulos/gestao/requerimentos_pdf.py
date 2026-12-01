"""Exportação do Modelo D5 (PDF oficial com campos editáveis) já preenchido."""
from functools import lru_cache
from io import BytesIO

from django.contrib.staticfiles import finders
from django.contrib.staticfiles.storage import staticfiles_storage
from django.core.exceptions import ObjectDoesNotExist
from django.utils import dateformat
from pypdf import PdfReader, PdfWriter
from pypdf.generic import BooleanObject, NameObject

from modulos.administracao.models import AssinaturaRequerimento
from modulos.qop.funcoes_pessoa import descricoes_funcoes_qop

MODELO_D5 = 'pdf/Modelo_D5.pdf'

UNIDADE_COLOCACAO = 'Regimento de Transmissões'
LOCAL = 'Porto'
PARTICULAS_NOME = {'da', 'das', 'de', 'do', 'dos', 'e'}
PROPOSTA_CURSO = (
    'O militar é merecedor e é do interesse da unidade que o militar frequente o curso.\n'
    'Propõe-se que seja considerado o oferecimento.'
)

# Linhas da «Matéria requerida»: o texto enche a 1.ª e continua nas seguintes.
CAMPOS_MATERIA = [f'Matéria requerida {n}' for n in range(1, 5)]
# Linhas do «2. Desempenho de funções»: funções da pessoa em QOP.
CAMPOS_FUNCOES = [f'2Desempenho de funções {n}' for n in range(1, 4)]
# Linhas da «Proposta»: texto do modelo de proposta escolhido ao exportar.
CAMPOS_PROPOSTA = [f'Proposta {n}' for n in range(1, 13)]
SEM_PROPOSTA = object()  # distingue «sem proposta» de «não indicada»
TAMANHO_LETRA = 10  # /DA dos campos: «/Helv 10 Tf»
MARGEM_CAMPO = 6  # pt descontados à largura do campo (margem interna e borda dos leitores)

try:
    from pypdf._codecs.core_font_metrics import CORE_FONT_METRICS
    _LARGURAS_HELVETICA = CORE_FONT_METRICS['Helvetica'].character_widths
except (ImportError, KeyError, AttributeError):  # módulo interno do pypdf: prevenir mudanças de versão
    _LARGURAS_HELVETICA = {}


def _relacionado(objeto, *atributos):
    """Segue uma cadeia de relações e devolve None se alguma não existir."""
    for atributo in atributos:
        if objeto is None:
            return None
        try:
            objeto = getattr(objeto, atributo)
        except (ObjectDoesNotExist, AttributeError):
            return None
    return objeto


def _data_militar(data):
    """Formato «25Nov26», igual ao da pré-visualização HTML."""
    if not data:
        return ''
    if data.month == 12:
        return f"{data:%d}Dec{data:%y}"
    return dateformat.format(data, 'dMy')


def _posto(user):
    identificacao = _relacionado(user, 'pessoa_vinculada_identificacao')
    carreira = _relacionado(user, 'pessoa_vinculada_carreira_qualificacao')
    partes = []
    if _relacionado(identificacao, 'posto_categoria_civil', 'abreviatura'):
        partes.append(identificacao.posto_abreviatura)
    forma = _relacionado(identificacao, 'forma_prestacao_servico', 'abreviatura')
    if forma in ('RV', 'RC'):
        partes.append(forma)
    elif forma == 'QP':
        arma = _relacionado(carreira, 'arma_servico', 'abreviatura')
        if arma:
            partes.append(arma)
    if _relacionado(identificacao, 'categoria_militar', 'extenso') == 'Praça':
        qualificacao = _relacionado(carreira, 'qualificacao_praca_rc_rv')
        if qualificacao:
            partes.append(f"''{qualificacao}''")
    return ' '.join(str(parte) for parte in partes if parte)


def _nome_proprio(nome):
    """«FERNANDO ANTÓNIO ANTUNES DA SILVA» -> «Fernando António Antunes da Silva»."""
    palavras = (nome or '').split()
    return ' '.join(
        palavra.lower() if indice and palavra.lower() in PARTICULAS_NOME else palavra.capitalize()
        for indice, palavra in enumerate(palavras)
    )


def dados_assinatura(assinatura):
    """(função, nome, posto) de quem assina; o posto manual prevalece sobre o da pessoa."""
    if not assinatura:
        return '', '', ''
    user = assinatura.user
    nome = _nome_proprio(_relacionado(user, 'pessoa_vinculada', 'nome')) if user else ''
    posto = assinatura.posto or (_posto(user) if user else '')
    return assinatura.funcao, nome, posto


# Caracteres que a codificação da letra do formulário (/Helv) não suporta.
_SUBSTITUICOES_PDF = str.maketrans({
    '“': '"', '”': '"', '„': '"', '«': '"', '»': '"',
    '‘': "'", '’': "'", '–': '-', '—': '-', '…': '...',
})


def _texto_pdf(texto):
    return (texto or '').translate(_SUBSTITUICOES_PDF)


def _largura_texto(texto):
    """Largura em pontos do texto em Helvetica ao tamanho dos campos."""
    padrao = _LARGURAS_HELVETICA.get('default', 556)
    return sum(_LARGURAS_HELVETICA.get(c, padrao) for c in texto) * TAMANHO_LETRA / 1000


def _quebrar_linhas(texto, larguras):
    """Quebra o texto pelas larguras dadas, sem partir palavras.

    Cada parágrafo (quebra de linha no texto) começa numa linha nova. Só uma palavra
    sozinha mais larga do que a linha inteira é partida. Devolve (linhas, sobra), em
    que «sobra» são as palavras que já não couberam nas linhas disponíveis.
    """
    paragrafos = [p.split() for p in _texto_pdf(texto).strip().splitlines()]
    linhas, indice = [], 0
    for numero, palavras in enumerate(paragrafos):
        palavras = list(palavras)
        if not palavras:
            # Parágrafo vazio: uma linha em branco (sem repetir nem ultrapassar o limite).
            if linhas and linhas[-1] and indice < len(larguras):
                linhas.append('')
                indice += 1
            continue
        while palavras:
            if indice >= len(larguras):
                return linhas, [w for p in [palavras] + paragrafos[numero + 1:] for w in p]
            largura, linha = larguras[indice], ''
            while palavras:
                candidata = f'{linha} {palavras[0]}'.strip()
                if _largura_texto(candidata) <= largura:
                    linha = candidata
                    palavras.pop(0)
                elif not linha:
                    palavra = palavras.pop(0)
                    corte = len(palavra)
                    while corte > 1 and _largura_texto(palavra[:corte]) > largura:
                        corte -= 1
                    linha = palavra[:corte]
                    palavras.insert(0, palavra[corte:])
                    break
                else:
                    break
            linhas.append(linha)
            indice += 1
    return linhas, []


def dividir_em_linhas(texto, larguras):
    """Distribui o texto pelas linhas (larguras em pontos), sem partir palavras.

    O que não couber nas linhas disponíveis é acrescentado à última, para não se perder.
    """
    linhas, sobra = _quebrar_linhas(texto, larguras)
    if sobra and linhas:
        linhas[-1] = f"{linhas[-1]} {' '.join(sobra)}".strip()
    return linhas


def texto_cabe(texto, campos):
    """Indica se o texto cabe nos campos indicados sem sobrar nada."""
    larguras = _larguras_modelo()
    return not _quebrar_linhas(texto, [larguras[c] for c in campos if c in larguras])[1]


@lru_cache(maxsize=1)
def _larguras_modelo():
    """Largura útil (pt) de cada campo do modelo, lida do retângulo no próprio PDF."""
    larguras = {}
    for pagina in PdfReader(_caminho_modelo()).pages:
        for anotacao in pagina.get('/Annots') or []:
            anotacao = anotacao.get_object()
            nome = anotacao.get('/T')
            if nome and '/Rect' in anotacao:
                x1, _, x2, _ = (float(v) for v in anotacao['/Rect'])
                larguras[str(nome)] = abs(x2 - x1) - MARGEM_CAMPO
    return larguras


def linhas_campos(texto, campos):
    """Divide o texto pelas linhas (campos) indicadas, à largura de cada uma."""
    larguras = _larguras_modelo()
    return dividir_em_linhas(texto, [larguras[campo] for campo in campos if campo in larguras])


def funcoes_requerente(user):
    """«Sargento Adjunto do Centro de Guerra Eletrónica; ...» a partir do QOP."""
    pessoa = _relacionado(user, 'pessoa_vinculada')
    return '; '.join(descricoes_funcoes_qop(pessoa)) if pessoa else ''


def valores_modelo_d5(requerimento, proposta=None, assinatura=None):
    """Valores dos campos do D5.

    «proposta» é o texto escolhido no modal (ou SEM_PROPOSTA). Se não for indicada,
    usa-se a proposta de curso quando o requerimento é de curso.
    «assinatura» é a AssinaturaRequerimento escolhida; por omissão, a primeira da lista.
    """
    user = requerimento.user
    data_colocacao = _relacionado(
        user, 'pessoa_vinculada_colocacao', 'data_colocacao_unidade_estabelecimento_orgao'
    )
    data_entrada = requerimento.data_entrada
    funcao_assinatura, nome_assinatura, posto_assinatura = dados_assinatura(
        assinatura or AssinaturaRequerimento.objects.select_related('user').first()
    )

    valores = {
        'CMD': 'CFT',
        'UEO': 'RTm',
        'Data do Requerimento 2': _data_militar(requerimento.data_requerimento),
        'REQUERIMENTO Registado com o N': f"{requerimento.numero}/{requerimento.ano}",
        'em Data': _data_militar(data_entrada),
        'de Nome': _relacionado(user, 'pessoa_vinculada', 'nome') or '',
        'PostoCategoria': _posto(user),
        'NIM': user.username,
        '1UEO de colocação': UNIDADE_COLOCACAO,
        'desde': _data_militar(data_colocacao),
        'Quartel em': LOCAL,
        'undefined': dateformat.format(data_entrada, 'd') if data_entrada else '',
        'de': dateformat.format(data_entrada, 'F').lower() if data_entrada else '',
        'de_2': dateformat.format(data_entrada, 'Y') if data_entrada else '',
        'Proposta 1234': funcao_assinatura,
        'Proposta 1235': nome_assinatura,
        'Proposta 1237': posto_assinatura,
    }
    valores.update(zip(CAMPOS_MATERIA, linhas_campos(requerimento.assunto, CAMPOS_MATERIA)))
    valores.update(zip(CAMPOS_FUNCOES, linhas_campos(funcoes_requerente(user), CAMPOS_FUNCOES)))
    if proposta is None and requerimento.curso:
        proposta = PROPOSTA_CURSO
    if proposta and proposta is not SEM_PROPOSTA:
        valores.update(zip(CAMPOS_PROPOSTA, linhas_campos(proposta, CAMPOS_PROPOSTA)))
    return valores


def _caminho_modelo():
    return finders.find(MODELO_D5) or staticfiles_storage.path(MODELO_D5)


def gerar_modelo_d5(requerimento, proposta=None, assinatura=None):
    """Devolve os bytes do Modelo D5 preenchido, mantendo os campos editáveis."""
    writer = PdfWriter(clone_from=PdfReader(_caminho_modelo()))
    valores = {
        campo: _texto_pdf(valor)
        for campo, valor in valores_modelo_d5(requerimento, proposta, assinatura).items()
    }
    for pagina in writer.pages:
        writer.update_page_form_field_values(pagina, valores, auto_regenerate=False)
    # Processo pendente: «Não» assinalado por omissão.
    writer.update_page_form_field_values(
        writer.pages[0], {'Sim': '/Off', 'Não': '/On'}, auto_regenerate=False
    )
    # Pede ao leitor que redesenhe os campos com o seu tipo de letra (acentos corretos).
    writer._root_object['/AcroForm'][NameObject('/NeedAppearances')] = BooleanObject(True)

    saida = BytesIO()
    writer.write(saida)
    return saida.getvalue()


def nome_ficheiro_modelo_d5(requerimento):
    return f"Modelo_D5_{requerimento.numero}_{requerimento.ano}_{requerimento.user.username}.pdf"
