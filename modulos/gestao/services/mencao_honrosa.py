"""Menção Honrosa pela conclusão de formação académica (documento Word, A4 horizontal)."""
import re
from io import BytesIO

from django.contrib.staticfiles import finders
from django.utils import timezone
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from docx.shared import Cm, Pt, RGBColor

from modulos.administracao.models import EntidadeAssinaCertificados

FUNDO = 'img/secpes/bg_mensao_honrosa.png'
ESCUDO = 'img/secform/sr.png'
LARGURA, ALTURA = Cm(29.7), Cm(21.0)
VERMELHO = RGBColor(0xC0, 0x00, 0x00)
LETRA = 'Arial'

GRAUS = {
    'BACHARELATO': 'Bacharelato',
    'LICENCIATURA': 'Licenciatura',
    'PÓS-GRADUAÇÃO': 'Pós-Graduação',
    'MESTRADO': 'Mestrado',
    'DOUTORAMENTO': 'Doutoramento',
}


def _identificacao(pessoa):
    """'Maj Tm JOÃO CARLOS FERREIRA MONTEIRO' (posto, forma/arma e nome completo, sem NIM)."""
    return pessoa._juntar(pessoa._posto(), pessoa._forma_ou_arma(), pessoa.nome or '')


GRAUS_FEMININOS = {'Licenciatura', 'Pós-Graduação', 'formação académica'}


def _formacao(pessoa):
    """'da Licenciatura em Direito' / 'do Mestrado em …' a partir das habilitações e do curso (ou da área)."""
    formacao = getattr(pessoa.user, 'pessoa_vinculada_formacao_academica', None)
    habilitacao = (getattr(formacao, 'habilitacoes_literarias', '') or '').strip()
    grau = GRAUS.get(habilitacao, habilitacao.capitalize() if habilitacao else 'formação académica')
    curso = (getattr(formacao, 'curso', '') or getattr(formacao, 'area', '') or '').strip()
    contracao = 'da' if grau in GRAUS_FEMININOS else 'do'
    return contracao, f'{grau} em {curso}' if curso else grau


def _paragrafo(documento, alinhamento=WD_ALIGN_PARAGRAPH.CENTER, antes=0, depois=0, recuo=None):
    paragrafo = documento.add_paragraph()
    formato = paragrafo.paragraph_format
    formato.alignment = alinhamento
    formato.space_before = Pt(antes)
    formato.space_after = Pt(depois)
    formato.line_spacing_rule = WD_LINE_SPACING.SINGLE
    if recuo is not None:
        formato.first_line_indent = recuo
    return paragrafo


def _texto(paragrafo, texto, tamanho, negrito=False, italico=False, cor=None):
    run = paragrafo.add_run(texto)
    run.font.name = LETRA
    run.font.size = Pt(tamanho)
    run.bold = negrito
    run.italic = italico
    if cor:
        run.font.color.rgb = cor
    return run


def _fundo(section, caminho):
    """Imagem a página inteira, atrás do texto, ancorada no cabeçalho (repete-se em todas as páginas)."""
    paragrafo = section.header.paragraphs[0]
    paragrafo.paragraph_format.space_after = Pt(0)
    inline = paragrafo.add_run().add_picture(caminho, width=LARGURA, height=ALTURA)._inline
    ancora = parse_xml(
        f'<wp:anchor {nsdecls("wp", "a", "pic", "r")} distT="0" distB="0" distL="0" distR="0" simplePos="0" '
        f'relativeHeight="0" behindDoc="1" locked="1" layoutInCell="1" allowOverlap="1">'
        f'<wp:simplePos x="0" y="0"/>'
        f'<wp:positionH relativeFrom="page"><wp:posOffset>0</wp:posOffset></wp:positionH>'
        f'<wp:positionV relativeFrom="page"><wp:posOffset>0</wp:posOffset></wp:positionV>'
        f'<wp:extent cx="{int(LARGURA)}" cy="{int(ALTURA)}"/>'
        f'<wp:effectExtent l="0" t="0" r="0" b="0"/><wp:wrapNone/>'
        f'<wp:docPr id="1000" name="Fundo"/><wp:cNvGraphicFramePr/></wp:anchor>'
    )
    ancora.append(inline.graphic)
    inline.getparent().replace(inline, ancora)


def _cabecalho(documento, escudo):
    linha = _paragrafo(documento)
    for texto in ('S.  ', None, '  R.'):
        if texto is None:
            linha.add_run().add_picture(escudo, height=Cm(1.4))
        else:
            # Sobe as letras para meia altura do escudo, como no certificado
            _texto(linha, texto, 11)._r.get_or_add_rPr().append(parse_xml(f'<w:position {nsdecls("w")} w:val="28"/>'))
    for texto, tamanho, negrito, antes in (
        ('MINISTÉRIO DA DEFESA NACIONAL', 11, False, 2),
        ('EXÉRCITO PORTUGUÊS', 11, True, 1),
        ('COMANDO DAS FORÇAS TERRESTRES', 11, False, 1),
    ):
        _texto(_paragrafo(documento, antes=antes), texto, tamanho, negrito)
    regimento = _paragrafo(documento, antes=2)
    for texto, tamanho in (('R', 16), ('EGIMENTO DE ', 13), ('T', 16), ('RANSMISSÕES', 13)):
        _texto(regimento, texto, tamanho, negrito=True)
    titulo = _paragrafo(documento, antes=12, depois=10)
    _texto(titulo, 'M', 32, negrito=True, cor=VERMELHO)
    _texto(titulo, 'ENÇÃO ', 26, negrito=True, cor=VERMELHO)
    _texto(titulo, 'H', 32, negrito=True, cor=VERMELHO)
    _texto(titulo, 'ONROSA', 26, negrito=True, cor=VERMELHO)


MESES = ('janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho',
         'agosto', 'setembro', 'outubro', 'novembro', 'dezembro')


def assinatura_certificados():
    """(entidade, nome, posto) de quem assina, configurado na Secção de Formação (como nos certificados)."""
    entidade = EntidadeAssinaCertificados.objects.filter(pk=1).first()
    if not entidade:
        return 'O COMANDANTE', '', ''
    for assina, nome, posto in (
        (entidade.assina_cmdt, entidade.cmdt_nome, entidade.cmdt_posto),
        (entidade.assina_2cmdt, entidade.scmdt_nome, entidade.scmdt_posto),
        (entidade.assina_outro, entidade.outro_nome, entidade.outro_posto),
    ):
        if assina:
            return entidade.entidade_que_assina or '', nome or '', posto or ''
    return entidade.entidade_que_assina or '', '', ''


def _assinatura(documento, assinatura, data):
    entidade, nome, posto = assinatura
    tamanho = 11.5
    _texto(_paragrafo(documento, antes=14), f'Quartel no Porto, {data.day} de {MESES[data.month - 1]} de {data.year}', tamanho)
    _texto(_paragrafo(documento, antes=2), entidade, tamanho)
    # Espaço para a assinatura manuscrita
    _texto(_paragrafo(documento, antes=38), nome, tamanho, italico=True)
    _texto(_paragrafo(documento), posto, tamanho)


def _mencao(documento, pessoa, escudo, assinatura, data):
    _cabecalho(documento, escudo)
    feminino = getattr(pessoa.genero, 'extenso', '') == 'Feminino'
    artigo = 'a' if feminino else 'o'
    nome = _identificacao(pessoa)
    contracao, formacao = _formacao(pessoa)
    tamanho = 11.5

    destinatario = _paragrafo(documento, WD_ALIGN_PARAGRAPH.LEFT, depois=6)
    _texto(destinatario, 'À ' if feminino else 'Ao ', tamanho + 0.5, negrito=True)
    _texto(destinatario, nome, tamanho + 0.5, negrito=True, italico=True)

    def corpo(*partes):
        paragrafo = _paragrafo(documento, WD_ALIGN_PARAGRAPH.JUSTIFY, depois=4, recuo=Cm(1.25))
        paragrafo.paragraph_format.line_spacing = 1.1
        for parte in partes:
            if isinstance(parte, tuple):
                _texto(paragrafo, parte[0], tamanho, negrito=True, italico=True)
            else:
                _texto(paragrafo, parte, tamanho)

    corpo(
        f'É com elevado apreço e reconhecimento que se distingue {artigo} ', (nome,),
        ', pela determinação, perseverança e exemplar sentido de responsabilidade demonstrados ao longo '
        f'do percurso académico que culminou com a conclusão, com sucesso, {contracao} ', (formacao,), '.',
    )
    corpo(
        'Merece especial reconhecimento a capacidade de conciliar as exigências inerentes à condição militar '
        'com o rigor da formação universitária, demonstrando que os valores da disciplina, da dedicação e do '
        'espírito de missão constituem fundamentos de uma permanente procura pela excelência, refletindo '
        'positivamente os valores que norteiam a Instituição Militar.'
    )
    corpo(
        f'Pelo mérito alcançado e pelo exemplo de permanente aperfeiçoamento, considera-se {artigo} militar '
        f'merecedor{"a" if feminino else ""} desta Menção Honrosa, como público testemunho de reconhecimento e apreço.'
    )
    _assinatura(documento, assinatura, data)


def nome_ficheiro(pessoa):
    """'Menção Honrosa - 04054220 Alf RC HENRIQUE DE MATOS FREITAS DO AMARAL.docx'"""
    identificacao = re.sub(r'[\\/:*?"<>|]+', ' ', pessoa.nim_posto_forma_arma_nome_completo).strip()
    return f'Menção Honrosa - {identificacao}.docx'


def gerar_mencao_honrosa(pessoa):
    """Devolve o .docx (bytes) da Menção Honrosa de uma pessoa, datado de hoje."""
    documento = Document()
    section = documento.sections[0]
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width, section.page_height = LARGURA, ALTURA
    section.left_margin = section.right_margin = Cm(3.2)
    section.top_margin = Cm(2.9)
    section.bottom_margin = Cm(2.9)
    section.header_distance = section.footer_distance = Cm(0)
    _fundo(section, finders.find(FUNDO))
    _mencao(documento, pessoa, finders.find(ESCUDO), assinatura_certificados(), timezone.localdate())

    saida = BytesIO()
    documento.save(saida)
    return saida.getvalue()
