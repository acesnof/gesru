"""One personnel snapshot shared by the print preview and the Word export."""
from datetime import date, datetime
from decimal import Decimal
from io import BytesIO
from pathlib import PurePosixPath

from django.contrib.staticfiles import finders
from django.db import models
from django.utils import timezone

from modulos.pessoas.vinculadas import models as pessoas
from modulos.qop.funcoes_pessoa import funcoes_qop_pessoa

CONSENTIMENTO_RGPD = (
    'Declaro, para os efeitos previstos no artigo 13º do Regulamento Geral de Proteção de Dados '
    '(EU) 2016/679 do Parlamento Europeu e do Conselho, de 27 de abril de 2016 (RGPD), prestar, '
    'por este meio, o meu consentimento para o tratamento dos meus dados pessoais contidos no formulário'
)


# Deliberately restricted to the three personnel tabs. In particular, there
# is no discovery of other reverse relations (accounts, justice, payroll...).
SECOES = (
    ('Dados Biográficos', (
        ('Dados gerais', pessoas.PessoaVinculada),
        ('Identificação', pessoas.PessoaVinculadaIdentificacao),
        ('Filiação', pessoas.PessoaVinculadaFiliacao),
        ('Naturalidade', pessoas.PessoaVinculadaNaturalidade),
        ('Estado civil', pessoas.PessoaVinculadaEstadoCivil),
        ('Descendentes', pessoas.PessoaVinculadaDescendentes),
        ('Residência', pessoas.PessoaVinculadaResidencia),
        ('Contactos', pessoas.PessoaVinculadaContactos),
        ('Formação académica', pessoas.PessoaVinculadaFormacaoAcademica),
        ('Documentos e outros dados', pessoas.PessoaVinculadaOutrosDados),
    )),
    ('Colocação', (
        ('Colocação geral e GMP/AGPS', pessoas.PessoaVinculadaColocacaoGeral),
        ('Funções, cargos e impedimentos', pessoas.PessoaVinculadaImpedimentoFuncaoCargo),
    )),
    ('Carreira', (
        ('Incorporação', pessoas.PessoaVinculadaCarreiraGeral),
        ('Qualificação', pessoas.PessoaVinculadaCarreiraQualificacao),
        ('Cursos', pessoas.PessoaVinculadaCarreiraCursos),
        ('Certificações', pessoas.PessoaVinculadaCarreiraCertificacoes),
    )),
)

LABELS = {
    'unidade_estabelecimento_orgao': 'U/E/O',
    'data_nascimento_pai': 'Data de nascimento do pai',
    'data_nascimento_mae': 'Data de nascimento da mãe',
    'emergencia_nome_contatar': 'Nome',
    'emergencia_numero_telefone': 'Telefone',
    'emergencia_numero_telemovel': 'Telemóvel',
    'emergencia_morada': 'Morada',
    'emergencia_codigo_postal': 'Código postal de emergência',
    'emergencia_localidade': 'Localidade do contacto de emergência',
    'data_validade_cartao_cidadao': 'Validade do Cartão de Cidadão',
    'data_validade_bim': 'Validade do BIM',
    'data_validade_cim': 'Validade do CIM',
    'data_validade_cartao_adm': 'Validade do cartão ADM',
    'data_validade_carta_conducao_civil': 'Validade da carta de condução civil',
    'data_validade_carta_conducao_militar': 'Validade da carta de condução militar',
    'qualificacao_oficial_qp': 'Qualificação de oficiais QP',
    'qualificacao_sargento_qp': 'Qualificação de sargentos QP',
    'qualificacao_praca_qp': 'Qualificação de praças QP',
    'qualificacao_oficial_rc_rv': 'Qualificação de oficiais RC/RV',
    'qualificacao_sargento_rc_rv': 'Qualificação de sargentos RC/RV',
    'qualificacao_praca_rc_rv': 'Qualificação de praças RC/RV',
    'classificacao': 'Classificação (nota do curso de ingresso/promoção)',
}

CAMPOS_OMITIDOS = {
    'user', 'conta_administrativa', 'codigo_antiguidade_relativa', 'em_formacao',
    'cenge', 'compge_cmd_seccmd', 'compge_pel1', 'compge_pel2', 'compge_pel3',
}


def _morada_completa(morada, codigo_postal, localidade):
    codigo = str(codigo_postal or '').strip()
    if len(codigo) == 7 and codigo.isdecimal():
        codigo = f'{codigo[:4]}-{codigo[4:]}'
    destino = ' - '.join(parte for parte in (codigo, str(localidade).strip() if localidade else '') if parte)
    return ', '.join(parte for parte in (str(morada or '').strip(), destino) if parte)


def _texto(valor):
    if isinstance(valor, bool):
        return 'Sim' if valor else 'Não'
    if isinstance(valor, datetime):
        if timezone.is_aware(valor):
            valor = timezone.localtime(valor)
        return valor.strftime('%d/%m/%Y %H:%M')
    if isinstance(valor, date):
        return valor.strftime('%d/%m/%Y')
    if isinstance(valor, Decimal):
        return format(valor, 'f').replace('.', ',')
    return str(valor).strip()


def _campos_registo(registo, incluir_internos=False):
    campos = []
    omitidos = {'user', 'conta_administrativa'} if incluir_internos else CAMPOS_OMITIDOS
    omitidos = set(omitidos) | {'acesso_a_aplicacao'}
    fields = list((*registo._meta.fields, *registo._meta.many_to_many))
    if isinstance(registo, pessoas.PessoaVinculadaOutrosDados):
        omitidos.update({
            'fav_assinada', 'email_siammfa', 'compromisso_etica_assinado',
            'notificacao_nota_apresentacao_assinada', 'numero_nota_apresentacao',
            'registo_criminal_entregue', 'autorizacao_rgpd', 'chave_movel_digital_valida',
        })
    if isinstance(registo, pessoas.PessoaVinculadaIdentificacao):
        omitidos = set(omitidos) | {'codigo_antiguidade_relativa', 'em_formacao', 'subcategoria_militar'}
        data_inicio = next(field for field in fields if field.name == 'data_inicio_situacao')
        fields.remove(data_inicio)
        posicao_situacao = next(i for i, field in enumerate(fields) if field.name == 'situacao_atual')
        fields.insert(posicao_situacao + 1, data_inicio)
    if incluir_internos and isinstance(registo, pessoas.PessoaVinculadaColocacaoGeral):
        omitidos = set(omitidos)
        subunidade = registo.subunidade.abreviatura if registo.subunidade else None
        omitidos.update({'cenge', 'compge_cmd_seccmd', 'compge_pel1', 'compge_pel2', 'compge_pel3'})
        if subunidade not in ('CCS', 'BTm/CCS'):
            omitidos.add('cmd_seccmd')
    for field in fields:
        if field.primary_key or field.name in omitidos:
            continue
        valor = getattr(registo, field.name)
        if isinstance(registo, pessoas.PessoaVinculadaIdentificacao) and field.name == 'posto_categoria_civil':
            valor = registo.posto_abreviatura
        if isinstance(registo, pessoas.PessoaVinculadaResidencia):
            if field.name == 'codigo_postal':
                continue
            if field.name == 'morada':
                localidade = registo.freguesia or registo.concelho or registo.distrito
                valor = _morada_completa(registo.morada, registo.codigo_postal, localidade)
        if isinstance(registo, pessoas.PessoaVinculadaContactos):
            if field.name in ('emergencia_codigo_postal', 'emergencia_localidade'):
                continue
            if field.name == 'emergencia_morada':
                valor = _morada_completa(registo.emergencia_morada, registo.emergencia_codigo_postal, registo.emergencia_localidade)
        if field.many_to_many:
            valor = '; '.join(str(obj) for obj in valor.all())
        if valor is None or valor == '':
            continue
        url = ''
        if isinstance(field, models.FileField):
            if not valor:
                continue
            url = valor.url
            valor = PurePosixPath(valor.name).name
        elif field.choices:
            valor = getattr(registo, f'get_{field.name}_display')()
        if field.name in ('codigo_postal', 'emergencia_codigo_postal') and len(str(valor)) == 7:
            valor = f'{str(valor)[:4]}-{str(valor)[4:]}'
        campos.append({'label': LABELS.get(field.name, str(field.verbose_name)), 'valor': _texto(valor), 'url': url, 'emergencia': field.name.startswith('emergencia_')})
    return campos


def _registos(model, user_id):
    fks = [f.name for f in model._meta.fields if f.is_relation and f.name != 'user']
    m2ms = [f.name for f in model._meta.many_to_many]
    return model.objects.filter(user_id=user_id).select_related(*fks).prefetch_related(*m2ms).order_by('pk')


def identidade_exportador(user):
    pessoa = getattr(user, 'pessoa_vinculada', None)
    if pessoa:
        return pessoa.nim_posto_forma_arma_nome_completo
    return ' · '.join(valor for valor in (user.get_full_name().strip(), user.username) if valor)


DIAS_SEMANA = ['segunda-feira', 'terça-feira', 'quarta-feira', 'quinta-feira', 'sexta-feira', 'sábado', 'domingo']
MESES_EXTENSO = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto',
                 'setembro', 'outubro', 'novembro', 'dezembro']


def autor_rodape(user):
    """Quem gerou/imprimiu, na forma curta (NIM, posto, forma/arma, primeiro e último nome)."""
    pessoa = getattr(user, 'pessoa_vinculada', None)
    if pessoa:
        return pessoa.nim_posto_forma_arma_primeiro_e_ultimo_nome
    return identidade_exportador(user)


def texto_rodape(emitido_em, exportador):
    """Rodapé: data por extenso e quem gerou/imprimiu a ficha."""
    data = (f'{DIAS_SEMANA[emitido_em.weekday()]}, {emitido_em.day} de {MESES_EXTENSO[emitido_em.month - 1]} '
            f'de {emitido_em.year}, às {emitido_em:%H:%M}')
    return f'Gerado em {data} por {exportador}'


def contexto_ficha(pessoa, exportador, incluir_internos=False):
    secoes = []
    outros_dados = None
    for titulo, blocos in SECOES:
        partes = []
        for subtitulo, model in blocos:
            registos = [pessoa] if model is pessoas.PessoaVinculada else _registos(model, pessoa.user_id)
            if model is pessoas.PessoaVinculadaOutrosDados and not registos:
                registos = [model(user_id=pessoa.user_id)]
            if model is pessoas.PessoaVinculadaOutrosDados:
                outros_dados = registos[0]
            fichas = []
            for registo in registos:
                campos = _campos_registo(registo, incluir_internos=incluir_internos)
                grupos = [('Contactos pessoais', [c for c in campos if not c['emergencia']]),
                          ('Contacto em caso de emergência', [c for c in campos if c['emergencia']])
                         ] if model is pessoas.PessoaVinculadaContactos else [('', campos)]
                for titulo_registo, valores in grupos:
                    if valores:
                        if model is pessoas.PessoaVinculadaResidencia:
                            por_label = {campo['label']: campo for campo in valores}
                            linhas = [
                                [por_label[label] for label in labels if label in por_label]
                                for labels in [('Distrito',), ('Concelho', 'Freguesia'), ('Morada',)]
                            ]
                            linhas = [linha for linha in linhas if linha]
                        else:
                            linhas = [valores[i:i + 2] for i in range(0, len(valores), 2)]
                        fichas.append({'titulo': titulo_registo, 'linhas': linhas})
            partes.append({'titulo': subtitulo, 'registos': fichas})
        secoes.append({'titulo': titulo, 'blocos': partes})
    funcoes = funcoes_qop_pessoa(pessoa)
    if funcoes:
        for secao in secoes:
            if secao['titulo'] == 'Colocação':
                secao['blocos'].append({
                    'titulo': 'Função em QOP', 'registos': funcoes, 'tabela': True,
                    'colunas': ['QOP', 'Subunidade/Órgão', 'Nº de Ordem', 'Cargo/Função',
                                'Data de início de funções'],
                })
    foto = pessoas.PessoaVinculadaFoto.objects.filter(user_id=pessoa.user_id).first()
    fotos = []
    if foto and foto.foto:
        fotos.append({'titulo': 'Fotografia', 'url': foto.url_frontal, 'ficheiro': foto.foto})
    colocacao = pessoas.PessoaVinculadaColocacaoGeral.objects.filter(user_id=pessoa.user_id).select_related('unidade_estabelecimento_orgao', 'subunidade').first()
    verificacoes = (
        ('chave_movel_digital_valida', 'Tenho', 'Não tenho', 'Assinatura/Chave Móvel Digital válida'),
        ('fav_assinada', 'Já assinei pelo menos uma vez', 'Ainda não assinei', 'uma FAV'),
        ('compromisso_etica_assinado', 'Assinei', 'Ainda não assinei',
         'a declaração de compromisso de tomada de conhecimento do Código de Ética e Conduta do Exército'),
        ('notificacao_nota_apresentacao_assinada', 'Assinei', 'Ainda não assinei',
         'a Notificação de tomada de conhecimento do teor da Nota de Apresentação'),
        ('registo_criminal_entregue', 'Já entreguei', 'Ainda não entreguei', 'o Registo Criminal'),
    )
    linhas_verificacoes = ['✓ Declaro que a informação constante desta ficha individual está correta.']
    for campo, afirmacao, negacao, complemento in verificacoes:
        confirmado = getattr(outros_dados, campo, False)
        inicio = f'✓ {afirmacao}' if confirmado else f'✗ {negacao}'
        texto = f'{inicio} {complemento}.'
        if campo == 'fav_assinada':
            email = (getattr(outros_dados, 'email_siammfa', '') or '').strip()
            if email:
                texto = f'{texto} · E-mail SIAMMFA: {email}'
        linhas_verificacoes.append(texto)
    linhas_verificacoes.append(f'✓ {CONSENTIMENTO_RGPD}')
    return {
        'pessoa': pessoa, 'identificacao': pessoa.nim_posto_forma_arma_nome_completo,
        'secoes': secoes, 'fotos': fotos, 'colocacao': colocacao,
        'emitido_em': timezone.localtime(), 'exportador': identidade_exportador(exportador),
        'verificacoes_admissao': linhas_verificacoes,
        'assinatura_nome': pessoa.nome or '',
        'assinatura_posto': ' '.join(pessoa.nim_posto_forma_arma.split()[1:]),
        'rodape': texto_rodape(timezone.localtime(), autor_rodape(exportador)),
        'rodape_css': texto_rodape(timezone.localtime(), autor_rodape(exportador)).replace(chr(92), '').replace('"', ''),
        'timezone_impressao': timezone.get_current_timezone_name(),
    }


def documento_word(contexto):
    from docx import Document
    from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Mm, Pt, RGBColor
    from PIL import Image, ImageOps

    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.top_margin = sec.left_margin = sec.right_margin = Mm(15)
    sec.bottom_margin = Mm(24)
    sec.footer_distance = Mm(10)
    # Rodapé: data por extenso e quem gerou (esquerda) · número da página (direita), com linha por cima
    from docx.enum.text import WD_TAB_ALIGNMENT
    rodape = sec.footer.paragraphs[0]
    rodape.text = ''
    rodape.paragraph_format.tab_stops.add_tab_stop(sec.page_width - sec.left_margin - sec.right_margin, WD_TAB_ALIGNMENT.RIGHT)
    bordas = OxmlElement('w:pBdr')
    linha = OxmlElement('w:top')
    for atributo, valor in (('w:val', 'single'), ('w:sz', '4'), ('w:space', '4'), ('w:color', '999999')):
        linha.set(qn(atributo), valor)
    bordas.append(linha)
    rodape._p.get_or_add_pPr().append(bordas)

    def campo(paragrafo, instrucao):
        for tipo, texto in (('begin', None), (None, instrucao), ('separate', None), (None, '1'), ('end', None)):
            run = paragrafo.add_run()
            run.font.size = Pt(7)
            run.font.name = 'Arial'
            if tipo:
                elemento = OxmlElement('w:fldChar')
                elemento.set(qn('w:fldCharType'), tipo)
                run._r.append(elemento)
            elif texto == instrucao:
                elemento = OxmlElement('w:instrText')
                elemento.set(qn('xml:space'), 'preserve')
                elemento.text = f' {instrucao} '
                run._r.append(elemento)
            else:
                run.text = texto

    for texto in (contexto['rodape'], '	Página '):
        run = rodape.add_run(texto)
        run.font.size = Pt(7)
        run.font.name = 'Arial'
    campo(rodape, 'PAGE')
    run = rodape.add_run(' de ')
    run.font.size = Pt(7)
    run.font.name = 'Arial'
    campo(rodape, 'NUMPAGES')
    for nome in ('Normal', 'Title', 'Heading 1', 'Heading 2', 'Heading 3'):
        style = doc.styles[nome]
        style.font.name = 'Arial'
        style.font.color.rgb = RGBColor.from_string('172A35')
    normal = doc.styles['Normal']
    normal.font.size = Pt(9)
    normal.paragraph_format.space_after = Pt(3)
    normal.paragraph_format.line_spacing = 1.05
    for nome, size in [('Title', 18), ('Heading 1', 13), ('Heading 2', 10)]:
        style = doc.styles[nome]
        style.font.size = Pt(size)
        style.font.bold = True
        style.paragraph_format.space_before = Pt(10)
        style.paragraph_format.space_after = Pt(5)
        style.paragraph_format.keep_with_next = True
    doc.core_properties.title = f'Ficha Individual {contexto["pessoa"].nome or contexto["pessoa"].user.username}'
    doc.core_properties.author = contexto['exportador']
    update_fields = OxmlElement('w:updateFields')
    update_fields.set(qn('w:val'), 'true')
    doc.settings.element.append(update_fields)

    def imagem(paragrafo, ficheiro, largura, altura=31):
        try:
            with ficheiro.open('rb') as stream:
                img = ImageOps.exif_transpose(Image.open(stream)).convert('RGBA')
                fundo = Image.new('RGBA', img.size, 'white')
                fundo.alpha_composite(img)
                img = fundo.convert('RGB')
                img.thumbnail((900, 1100))
                fator = min(largura / img.width, altura / img.height)
                tamanho = (Mm(img.width * fator), Mm(img.height * fator))
                output = BytesIO()
                img.save(output, format='PNG')
            output.seek(0)
            paragrafo.add_run().add_picture(output, width=tamanho[0], height=tamanho[1])
        except (OSError, ValueError):
            paragrafo.add_run('Fotografia indisponível')

    def tabela_cabecalho(larguras):
        tabela = doc.add_table(rows=1, cols=2)
        tabela.autofit = False
        tabela.alignment = WD_TABLE_ALIGNMENT.CENTER
        for col, cell, largura in zip(tabela.columns, tabela.rows[0].cells, larguras):
            col.width = cell.width = Mm(largura)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        borders = OxmlElement('w:tblBorders')
        for lado in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
            border = OxmlElement('w:' + lado)
            border.set(qn('w:val'), 'nil')
            borders.append(border)
        tabela._tbl.tblPr.append(borders)
        tabela.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
        return tabela.rows[0].cells

    # Same two bands as the preview: institutional header first, then the
    # person's identity with the frontal photo against the right page margin.
    logo_cell, title_cell = tabela_cabecalho((26, 154))
    logo = finders.find('img/logos/brasao_rtm.png')
    if logo:
        logo_cell.paragraphs[0].add_run().add_picture(logo, width=Mm(18))
    p = title_cell.paragraphs[0]
    p.add_run('REGIMENTO DE TRANSMISSÕES').bold = True
    p = title_cell.add_paragraph('FICHA INDIVIDUAL', style='Title')
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(4)
    ppr = p._p.get_or_add_pPr()
    borders = OxmlElement('w:pBdr')
    for lado in ('top', 'left', 'bottom', 'right'):
        border = OxmlElement('w:' + lado)
        border.set(qn('w:val'), 'nil')
        borders.append(border)
    ppr.append(borders)
    title_cell.add_paragraph('Dados Biográficos · Colocação · Carreira')
    separador = doc.add_paragraph()
    separador.paragraph_format.space_after = Pt(2)
    separador.paragraph_format.space_before = Pt(0)
    separador.paragraph_format.line_spacing = Pt(3)
    left, right = tabela_cabecalho((150, 30))
    p = left.paragraphs[0]
    run = p.add_run(contexto['pessoa'].nome or contexto['pessoa'].user.username)
    run.bold = True
    run.font.size = Pt(12)
    p = left.add_paragraph(contexto['identificacao'])
    p.runs[0].bold = True
    colocacao = contexto['colocacao']
    if colocacao:
        for valor in (colocacao.unidade_estabelecimento_orgao,
                      (colocacao.subunidade.extenso or str(colocacao.subunidade)) if colocacao.subunidade else None):
            if valor:
                left.add_paragraph(str(valor))
    for foto in contexto['fotos']:
        p = right.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p.paragraph_format.space_after = Pt(0)
        imagem(p, foto['ficheiro'], 24, 31)

    for numero, grupo in enumerate(contexto['secoes'], 1):
        doc.add_heading(f'{numero}  {grupo["titulo"]}', level=1)
        for indice, bloco in enumerate(grupo['blocos'], 1):
            doc.add_heading(f'{numero}.{indice}  {bloco["titulo"]}', level=2)
            if not bloco['registos']:
                doc.add_paragraph('Sem informação registada.').runs[0].italic = True
                continue
            if bloco.get('tabela'):
                tabela = doc.add_table(rows=1, cols=len(bloco['colunas']))
                tabela.style = 'Table Grid'
                tabela.alignment = WD_TABLE_ALIGNMENT.CENTER
                tabela.autofit = False
                larguras = (28, 66, 12, 38, 36)
                for col, cell, largura, titulo in zip(tabela.columns, tabela.rows[0].cells, larguras, bloco['colunas']):
                    col.width = cell.width = Mm(largura)
                    cell.text = titulo
                    shade = OxmlElement('w:shd')
                    shade.set(qn('w:fill'), 'EAF5EF')
                    cell._tc.get_or_add_tcPr().append(shade)
                tabela.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
                for registo in bloco['registos']:
                    row = tabela.add_row()
                    row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
                    for cell, valor, largura in zip(row.cells, registo['celulas'], larguras):
                        cell.width = Mm(largura)
                        cell.text = valor
                for indice_linha, row in enumerate(tabela.rows):
                    for cell in row.cells:
                        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
                        for p in cell.paragraphs:
                            p.paragraph_format.space_before = Pt(3)
                            p.paragraph_format.space_after = Pt(3)
                            for run in p.runs:
                                run.font.size = Pt(8)
                                run.bold = indice_linha == 0
                doc.add_paragraph().paragraph_format.space_after = Pt(0)
                continue
            for idx, registo in enumerate(bloco['registos'], 1):
                if registo.get('titulo') or len(bloco['registos']) > 1:
                    p = doc.add_paragraph(registo.get('titulo') or f'Registo {idx}')
                    p.paragraph_format.keep_with_next = True
                    p.runs[0].bold = True
                tabela = doc.add_table(rows=0, cols=4)
                tabela.style = 'Table Grid'
                tabela.alignment = WD_TABLE_ALIGNMENT.CENTER
                tabela.autofit = False
                for col, width in zip(tabela.columns, (35, 55, 35, 55)):
                    col.width = Mm(width)
                for linha in registo['linhas']:
                    row = tabela.add_row()
                    row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
                    for i, campo in enumerate(linha):
                        label, value = row.cells[i * 2], row.cells[i * 2 + 1]
                        label.text, value.text = campo['label'], campo['valor']
                        shade = OxmlElement('w:shd')
                        shade.set(qn('w:fill'), 'EFF3F5')
                        label._tc.get_or_add_tcPr().append(shade)
                        for run in label.paragraphs[0].runs:
                            run.bold = True
                    if len(linha) == 1:
                        row.cells[1].merge(row.cells[3])
                    for cell in row.cells:
                        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
                        for p in cell.paragraphs:
                            p.paragraph_format.space_after = Pt(3)
                            p.paragraph_format.space_before = Pt(3)
                            for run in p.runs:
                                run.font.size = Pt(8)
                doc.add_paragraph().paragraph_format.space_after = Pt(0)

    # Declaração final (a pessoa atesta que a informação está correta)
    hoje = contexto['emitido_em']
    meses = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto',
             'setembro', 'outubro', 'novembro', 'dezembro']
    # Bloco inteiro na mesma página (se não couber, passa para a seguinte), precedido de linha separadora
    linhas_declaracao = [
        *((texto, 3, WD_ALIGN_PARAGRAPH.LEFT) for texto in contexto['verificacoes_admissao']),
        (f'Quartel em Porto, {hoje.day} de {meses[hoje.month - 1]} de {hoje.year}', 12, WD_ALIGN_PARAGRAPH.CENTER),
        ('O Declarante,', 10, WD_ALIGN_PARAGRAPH.CENTER),
        ('___________________________', 28, WD_ALIGN_PARAGRAPH.CENTER),
        ('________', 14, WD_ALIGN_PARAGRAPH.CENTER),
        (contexto['assinatura_nome'], 4, WD_ALIGN_PARAGRAPH.CENTER),
        (contexto['assinatura_posto'], 0, WD_ALIGN_PARAGRAPH.CENTER),
    ]
    for indice, (texto, espaco, alinhamento) in enumerate(linhas_declaracao):
        p = doc.add_paragraph()
        run = p.add_run(texto)
        run.font.name = 'Arial'
        run.font.size = Pt(9)
        p.alignment = alinhamento
        formato = p.paragraph_format
        formato.space_before = Pt(espaco)
        formato.space_after = Pt(0)
        formato.keep_together = True
        formato.keep_with_next = indice < len(linhas_declaracao) - 1
        if indice == 0:
            # linha separadora por cima da declaração
            formato.space_before = Pt(24)
            bordas = OxmlElement('w:pBdr')
            topo = OxmlElement('w:top')
            for atributo, valor in (('w:val', 'single'), ('w:sz', '6'), ('w:space', '10'), ('w:color', '294F68')):
                topo.set(qn(atributo), valor)
            bordas.append(topo)
            p._p.get_or_add_pPr().append(bordas)

    output = BytesIO()
    doc.save(output)
    return output.getvalue()
