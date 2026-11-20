"""Word editável com a paginação e os elementos gráficos da impressão."""
from io import BytesIO
from functools import lru_cache
import re

from bs4 import BeautifulSoup, NavigableString
from django.contrib.staticfiles import finders
from django.http import HttpResponse
from django.utils.http import content_disposition_header
from django.template.loader import render_to_string
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ROW_HEIGHT_RULE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont


# As mesmas medidas estão no @media print do relatório (A4, margens de 12 mm).
FONT_SIZE = 9.5
LINE_HEIGHT = 19
CONTENT_WIDTH = Mm(186 * .98)
PX_TO_PT = FONT_SIZE / 18


def _paragraph_format(paragraph, line_height=LINE_HEIGHT):
    fmt = paragraph.paragraph_format
    fmt.space_before = fmt.space_after = Pt(0)
    fmt.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    fmt.line_spacing = Pt(line_height)
    fmt.widow_control = False
    paragraph.style = 'Normal'
    return paragraph


def _border(element, edge, size=4):
    border = OxmlElement(f'w:{edge}')
    for key, value in {'val': 'single', 'sz': str(size), 'color': '000000'}.items():
        border.set(qn(f'w:{key}'), value)
    element.append(border)


def _inline_tokens(node, bold=False, underline=False, uppercase=False):
    if isinstance(node, NavigableString):
        text = re.sub(r'\s+', ' ', str(node))
        yield ('text', text.upper() if uppercase else text, bold, underline)
        return
    style = node.get('style', '')
    if node.name == 'br':
        yield ('break',)
    elif node.name == 'img':
        yield ('image',)
    elif node.name == 'i':
        classes = node.get('class', [])
        icon = '\uf0e0' if 'fa-envelope' in classes else ('\uf67d' if 'fa-phone-office' in classes else '\uf1ac')
        yield ('icon', icon)
    else:
        for child in node.children:
            yield from _inline_tokens(
                child, bold or node.name in ('b', 'strong') or 'font-weight: bold' in style,
                underline or node.name == 'u', uppercase or 'text-transform: uppercase' in style)


@lru_cache(maxsize=3)
def _footer_icon(glyph):
    """Usa o mesmo Font Awesome do HTML sem exigir a fonte instalada no Word."""
    path = finders.find('assets/font-awesome-pro/webfonts/fa-solid-900.ttf')
    if not path:
        return None
    font = ImageFont.truetype(path, 120)
    left, top, right, bottom = font.getbbox(glyph)
    image = Image.new('RGBA', (right - left, bottom - top), (255, 255, 255, 0))
    ImageDraw.Draw(image).text((-left, -top), glyph, font=font, fill='black')
    stream = BytesIO()
    image.save(stream, format='PNG')
    return stream.getvalue(), image.width / image.height


def _cell_paragraph(cell, paragraph, *, size=FONT_SIZE, line_height=LINE_HEIGHT, trim_end=False):
    """Preserva recuos, alinhamento, maiúsculas e todas as linhas do HTML impresso."""
    _paragraph_format(paragraph, line_height)
    style = cell.get('style', '')
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER if 'text-align: center' in style else WD_ALIGN_PARAGRAPH.JUSTIFY
    indent = re.search(r'padding-left:\s*(\d+)px', style)
    if indent:
        paragraph.paragraph_format.left_indent = Pt(int(indent[1]) * PX_TO_PT)
    tokens = list(_inline_tokens(cell))
    # Ignora apenas a indentação do código HTML, mantendo os <br> explícitos.
    tokens = [token for token in tokens if token[0] != 'text' or token[1].strip()]
    if tokens and tokens[-1][0] == 'break':
        tokens.pop()
    if trim_end:
        while tokens and tokens[-1][0] == 'break':
            tokens.pop()
    for index, token in enumerate(tokens):
        if token[0] == 'text' and (index == len(tokens) - 1 or tokens[index + 1][0] == 'break'):
            tokens[index] = ('text', token[1].rstrip(), token[2], token[3])
    at_line_start = True
    for token in tokens:
        if token[0] == 'break':
            run = paragraph.add_run()
            run.font.size = Pt(size)
            run.add_break()
            at_line_start = True
        elif token[0] == 'icon':
            icon = _footer_icon(token[1])
            if icon:
                paragraph.add_run().add_picture(BytesIO(icon[0]), height=Pt(size), width=Pt(size * icon[1]))
            at_line_start = False
        elif token[0] == 'image':
            path = finders.find('img/icones/sr_c.png')
            if path:
                paragraph.add_run().add_picture(path, width=Pt(64))
                paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.AT_LEAST
                paragraph.paragraph_format.line_spacing = Pt(line_height)
            at_line_start = False
        else:
            text = token[1].lstrip() if at_line_start else token[1]
            run = paragraph.add_run(text)
            run.font.size = Pt(size)
            run.bold, run.underline = token[2], token[3]
            at_line_start = False
    return paragraph


def _table_layout(table, widths):
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    for column, width in zip(table.columns, widths):
        column.width = width
    margins = OxmlElement('w:tblCellMar')
    for edge in ('top', 'left', 'bottom', 'right'):
        item = OxmlElement(f'w:{edge}')
        item.set(qn('w:w'), '0')
        item.set(qn('w:type'), 'dxa')
        margins.append(item)
    table._tbl.tblPr.append(margins)
    for row in table.rows:
        for cell, width in zip(row.cells, widths):
            cell.width = width
    return table


def _classification(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run('NÃO CLASSIFICADO')
    run.bold = True
    run.font.size = Pt(FONT_SIZE)
    run.font.color.rgb = RGBColor(255, 0, 0)


def _contact_footer(section, source):
    footer = section.footer
    _paragraph_format(footer.paragraphs[0], 1)
    table = footer.add_table(rows=1, cols=7, width=CONTENT_WIDTH)
    widths = [int(CONTENT_WIDTH * part / 70) for part in (10, 20, 5, 10, 5, 10, 10)]
    _table_layout(table, widths)
    borders = OxmlElement('w:tblBorders')
    _border(borders, 'top', 8)
    table._tbl.tblPr.append(borders)
    for source_cell, cell in zip(source.select('tr > td'), table.rows[0].cells):
        _cell_paragraph(source_cell, cell.paragraphs[0], size=6, line_height=8.4)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
        cell.paragraphs[0].paragraph_format.right_indent = Pt(0)
    classification = footer.add_paragraph()
    _paragraph_format(classification, 12)
    classification.paragraph_format.space_before = Mm(17)
    _classification(classification)
    classification.paragraph_format.right_indent = Pt(0)


def _signature(document, source):
    rows = source.find_all('tr', recursive=False) or source.select('tbody > tr')
    table = _table_layout(document.add_table(rows=2, cols=3),
                          [int(CONTENT_WIDTH * n) for n in (.55, .40, .05)])
    title_cell = rows[0].find_all('td', recursive=False)[1]
    paragraph = _cell_paragraph(title_cell, table.cell(0, 1).paragraphs[0])
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.right_indent = Pt(0)
    paragraph.paragraph_format.space_before = Pt(3)
    table.rows[1].height, table.rows[1].height_rule = Pt(106), WD_ROW_HEIGHT_RULE.EXACTLY
    borders = OxmlElement('w:tcBorders')
    for edge in ('top', 'left', 'bottom', 'right'):
        _border(borders, edge)
    table.cell(1, 1)._tc.get_or_add_tcPr().append(borders)
    paragraph = document.add_paragraph()
    _cell_paragraph(rows[2].find('td'), paragraph, trim_end=True)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT


def exportar_relatorio_final(request, context):
    html = render_to_string('gestao/em/secform/formandos/relatorio_final.html', context, request=request)
    soup = BeautifulSoup(html, 'html.parser')
    document = Document()
    # O HTML não justifica a última linha antes de <br>; o Word precisa desta opção.
    compatibility = document.settings.element.find(qn('w:compat'))
    if compatibility is None:
        compatibility = OxmlElement('w:compat')
        document.settings.element.append(compatibility)
    compatibility.append(OxmlElement('w:doNotExpandShiftReturn'))
    section = document.sections[0]
    section.page_width, section.page_height = Mm(210), Mm(297)
    section.top_margin = section.left_margin = section.right_margin = Mm(12)
    section.bottom_margin = Mm(40)
    section.header_distance = Mm(4)
    section.footer_distance = Mm(12)
    normal = document.styles['Normal']
    normal.font.name, normal.font.size = 'Arial', Pt(FONT_SIZE)
    normal.paragraph_format.space_before = normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.right_indent = Mm(186 * .02)
    _classification(_paragraph_format(section.header.paragraphs[0], 12))
    section.header.paragraphs[0].paragraph_format.right_indent = Pt(0)
    # Desloca a classificação até ao topo da área imprimível sem empurrar o corpo.
    position = OxmlElement('w:position')
    position.set(qn('w:val'), '-45')
    section.header.paragraphs[0].runs[0]._r.get_or_add_rPr().append(position)
    _contact_footer(section, soup.select_one('.report-contact-footer'))

    for index, sheet in enumerate(soup.select('div.landscape')):
        for hidden in sheet.select('[id="nao_imprimir"]'):
            hidden.decompose()
        first = True
        for table in sheet.find_all('table', recursive=False):
            if 'report-contact-footer' in table.get('class', []):
                continue
            if table.find('td', colspan=True):
                _signature(document, table)
                continue
            for cell in table.find_all('td'):
                paragraph = document.add_paragraph()
                starts_page = index and first
                if starts_page:
                    paragraph.paragraph_format.page_break_before = True
                first = False
                letterhead = 'report-letterhead' in cell.get('class', [])
                _cell_paragraph(cell, paragraph, size=8.5 if letterhead else FONT_SIZE,
                                line_height=12.75 if letterhead else (18 if starts_page else LINE_HEIGHT))
                paragraph.paragraph_format.space_after = Pt(1.2)
                if letterhead:
                    paragraph.paragraph_format.space_before = Pt(1)

    stream = BytesIO()
    document.save(stream)
    response = HttpResponse(stream.getvalue(), content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
    curso = context['formacao'].formacao_em_curso if context.get('formacao') else None
    if curso and curso.pfa:
        plano = curso.pfa
        numero = str(plano.numero or '').split('/')[0].lstrip('0') or '0'
        dados_curso = f'{numero}º {plano.oferta_formativa.designacao} - PFA {plano.pfa.ano}'
    else:
        dados_curso = 'Dados do curso'
    # Remove os caracteres que não são permitidos em nomes de ficheiros Windows.
    dados_curso = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '-', dados_curso).strip(' .')
    response['Content-Disposition'] = content_disposition_header(True, f'Relatório Final - {dados_curso}.docx')
    return response
