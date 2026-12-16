"""Anuário da Secção de Formação: dados do ano, pré-visualização e exportação para Word.

Segue o modelo «ANUÁRIO 2024 SecForm»: 1. Acontecimentos de relevo (uma tabela por Enquadramento da oferta
formativa, p. ex. Formação Contínua / Inicial / Progressão na Carreira, e a constituição das turmas),
2. Manuais, regulamentos e outras publicações e 3. Diversos.

Os cursos são os do PFA confirmados no ano cuja oferta formativa tem pelo menos um enquadramento; um curso com
vários enquadramentos aparece em todas essas tabelas (e uma só vez nas turmas). Os formandos vêm da Formação em
Curso associada a cada curso.
O que o GesRUD não tem fica assinalado a amarelo (no ecrã, na impressão e no Word).
"""
from io import BytesIO
from string import ascii_lowercase
import re

from django.db.models import Q
from django.http import HttpResponse
from django.utils import timezone
from django.utils.http import content_disposition_header

from modulos.pessoas.vinculadas.models import (
    FormacaoEmCurso, FormandosFormacaoEmCurso, FormandosPerfil, OfertaFormativaEnquadramento, PFACursos,
)


MESES = ('Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dec')
PARTICULAS = {'de', 'da', 'do', 'das', 'dos', 'e', 'd'}

AVISO_SEM_CURSOS = 'Sem cursos registados no GesRUD neste ano. Confirmar.'
AVISO_SEM_FORMANDOS = 'Sem formandos registados no GesRUD.'
AVISO_NAO_EM_CURSO = 'Curso do PFA sem registo em Formação em Curso: sem formandos no GesRUD.'
AVISO_SEM_DESCRICAO = 'Sem descrição na Oferta Formativa do GesRUD.'
AVISO_SEM_DATAS = 'Sem datas'
AVISO_SECCAO_MANUAL = 'Informação não registada no GesRUD. Preencher manualmente.'
AVISOS_FORMANDO = {'nim': 'Sem NIM', 'posto': 'Sem posto', 'nome': 'Sem nome', 'unidade': 'Sem unidade'}

SECCOES_MANUAIS = (
    ('2.', 'MANUAIS, REGULAMENTOS E OUTRAS PUBLICAÇÕES'),
    ('3.', 'DIVERSOS'),
)


def data_anuario(valor):
    """04Jan24 (formato do anuário, com Dec em dezembro)."""
    return f'{valor.day:02d}{MESES[valor.month - 1]}{valor.year % 100:02d}' if valor else ''


def numero_curso(numero):
    numero = (numero or '').strip()
    return numero.zfill(2) if numero.isdigit() else numero


def nome_proprio(nome):
    """'JOÃO DA SILVA' -> 'João da Silva' (como no anuário)."""
    palavras = re.sub(r'\s+', ' ', nome or '').strip().split(' ')
    return ' '.join(
        p.lower() if i and p.lower() in PARTICULAS else '-'.join(s[:1].upper() + s[1:].lower() for s in p.split('-'))
        for i, p in enumerate(palavras) if p
    )


def anos_disponiveis(ano_atual=None):
    ano_atual = ano_atual or timezone.localdate().year
    anos = set(PFACursos.objects.filter(data_inicio__isnull=False, estado='Confirmado').values_list(
        'data_inicio__year', flat=True).distinct())
    anos.add(ano_atual)
    return sorted(anos, reverse=True)


def _formando(inscricao, perfis):
    if inscricao.user_id:
        user = inscricao.user
        pessoa = getattr(user, 'pessoa_vinculada', None)
        ident = getattr(user, 'pessoa_vinculada_identificacao', None)
        posto = ident.posto_abreviatura if ident and ident.posto_categoria_civil_id else ''
        forma = getattr(getattr(ident, 'forma_prestacao_servico', None), 'abreviatura', '') or ''
        if posto and forma and forma.upper() != 'QP':
            posto = f'{posto} {forma}'
        nim, nome = user.username, getattr(pessoa, 'nome', '')
        perfil = perfis.get(('user', user.pk))
        unidade = getattr(getattr(perfil, 'ueo', None), 'abreviatura', '')
        ordem = getattr(getattr(ident, 'posto_categoria_civil', None), 'ordem', None)
    else:
        externo = inscricao.user_nao_vinculado
        posto_obj = getattr(externo, 'posto_categoria_civil', None)
        posto = getattr(posto_obj, 'abreviatura', '') or ''
        nim, nome = getattr(externo, 'nim', ''), getattr(externo, 'nome', '')
        perfil = perfis.get(('externo', getattr(externo, 'pk', None)))
        unidade = (getattr(getattr(perfil, 'ueo', None), 'abreviatura', '')
                   or getattr(getattr(externo, 'unidade_estabelecimento_orgao', None), 'abreviatura', ''))
        ordem = getattr(posto_obj, 'ordem', None)
    linha = {'nim': (nim or '').strip(), 'posto': (posto or '').strip(), 'nome': nome_proprio(nome),
             'unidade': (unidade or '').strip()}
    linha['faltas'] = [campo for campo, valor in linha.items() if not valor]
    linha['_ordem'] = (ordem is None, ordem or 0, linha['nome'].lower())
    return linha


def _formandos_por_curso(cursos_ids):
    inscricoes = list(FormandosFormacaoEmCurso.objects.filter(formacao_em_curso_id__in=cursos_ids).filter(
        Q(user_id__isnull=False) | Q(user_nao_vinculado_id__isnull=False)
    ).exclude(aumento_abate='Abate').select_related(
        'user__pessoa_vinculada', 'user__pessoa_vinculada_identificacao__posto_categoria_civil',
        'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
        'user_nao_vinculado__posto_categoria_civil', 'user_nao_vinculado__unidade_estabelecimento_orgao',
    ).order_by('pk'))
    users = {i.user_id for i in inscricoes if i.user_id}
    externos = {i.user_nao_vinculado_id for i in inscricoes if not i.user_id}
    perfis = {}
    for perfil in FormandosPerfil.objects.filter(
            Q(user_id__in=users) | Q(user_nao_vinculado_id__in=externos)).select_related('ueo').order_by('pk'):
        chave = ('user', perfil.user_id) if perfil.user_id else ('externo', perfil.user_nao_vinculado_id)
        perfis.setdefault(chave, perfil)
    por_curso = {}
    for inscricao in inscricoes:
        por_curso.setdefault(inscricao.formacao_em_curso_id, []).append(_formando(inscricao, perfis))
    for linhas in por_curso.values():
        linhas.sort(key=lambda linha: linha.pop('_ordem'))
    return por_curso


def _curso(pfa_curso, formandos, em_curso, enquadramentos):
    """Um curso do PFA; em_curso indica se tem registo em Formação em Curso (de onde vêm os formandos)."""
    oferta = pfa_curso.oferta_formativa
    designacao = (getattr(oferta, 'designacao', '') or '').strip()
    inicio, fim = data_anuario(pfa_curso.data_inicio), data_anuario(pfa_curso.data_fim)
    descricao = [p.strip() for p in re.split(r'[\r\n]+', getattr(oferta, 'finalidade', '') or '') if p.strip()]
    return {
        'id': pfa_curso.pk, 'numero': numero_curso(pfa_curso.numero), 'designacao': designacao,
        'inicio': inicio, 'fim': fim, 'periodo': f'{inicio} a {fim}' if inicio and fim else '',
        'enquadramentos': set(enquadramentos), 'em_curso': em_curso,
        'formandos': formandos, 'total_formandos': len(formandos), 'descricao': descricao,
    }


def dados_anuario(ano):
    cursos_pfa = list(PFACursos.objects.filter(
        data_inicio__year=ano, estado='Confirmado', oferta_formativa__enquadramentos__isnull=False,
    ).distinct().select_related('oferta_formativa').prefetch_related('oferta_formativa__enquadramentos').order_by(
        'data_inicio', 'data_fim', 'numero', 'pk'))
    em_curso = {}
    for formacao_id, pfa_id in FormacaoEmCurso.objects.filter(pfa__in=cursos_pfa).values_list('pk', 'pfa_id'):
        em_curso.setdefault(pfa_id, []).append(formacao_id)
    formandos = _formandos_por_curso([f for ids in em_curso.values() for f in ids])
    cursos = [_curso(c, [f for fid in em_curso.get(c.pk, []) for f in formandos.get(fid, [])], c.pk in em_curso,
                     [e.pk for e in c.oferta_formativa.enquadramentos.all()])
              for c in cursos_pfa]
    return montar_anuario(ano, cursos, list(OfertaFormativaEnquadramento.objects.all()))


def montar_anuario(ano, cursos, enquadramentos):
    """Uma tabela por enquadramento (pela ordem definida); o curso entra em todas as dos seus enquadramentos.
    Cursos sem enquadramento não entram no anuário. Os cursos chegam já ordenados por data."""
    cursos = [c for c in cursos if c['enquadramentos']]
    grupos = [{'letra': f'{letra}.', 'titulo': e.nome, 'cursos': [c for c in cursos if e.pk in c['enquadramentos']]}
              for letra, e in zip(ascii_lowercase, enquadramentos)]
    faltas = sum(len(f['faltas']) for c in cursos for f in c['formandos'])
    faltas += sum(1 for c in cursos if not c['formandos']) + sum(1 for c in cursos if not c['descricao'])
    faltas += sum(1 for c in cursos if not c['periodo']) + sum(1 for c in cursos if not c['numero'])
    faltas += sum(1 for g in grupos if not g['cursos']) + len(SECCOES_MANUAIS)
    return {
        'ano': ano, 'cursos': cursos, 'faltas': faltas, 'grupos': grupos,
        'letra_turmas': f'{ascii_lowercase[len(grupos)]}.',
        'seccoes_manuais': [{'numero': n, 'titulo': t} for n, t in SECCOES_MANUAIS],
    }


# ---------------------------------------------------------------- Word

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
    # Margens, cabeçalho e rodapé iguais aos do anuário da Secção de Pessoal
    seccao.left_margin, seccao.right_margin = Cm(2), Cm(1.8)
    seccao.top_margin, seccao.bottom_margin = Cm(2.6), Cm(2.0)
    seccao.header_distance, seccao.footer_distance = Cm(0.6), Cm(0.6)
    from .anuario_secpes import _cabecalho_rodape_word
    _cabecalho_rodape_word(seccao, 17.0)
    normal = documento.styles['Normal']
    normal.font.name, normal.font.size = 'Arial', Pt(11)
    normal.element.rPr.rFonts.set(qn('w:eastAsia'), 'Arial')
    normal.paragraph_format.space_before = normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.line_spacing = 1.15

    def paragrafo(texto='', *, negrito=False, alinhamento=None, recuo=0, depois=0, antes=0, falta=False):
        p = documento.add_paragraph()
        p.alignment = alinhamento
        p.paragraph_format.left_indent = Cm(recuo)
        p.paragraph_format.space_after, p.paragraph_format.space_before = Pt(depois), Pt(antes)
        if texto:
            run = p.add_run(texto)
            run.bold = negrito
            if falta:
                run.font.highlight_color = WD_COLOR_INDEX.YELLOW
        return p

    def sombrear(celula):
        shd = OxmlElement('w:shd')
        shd.set(qn('w:val'), 'clear')
        shd.set(qn('w:color'), 'auto')
        shd.set(qn('w:fill'), 'FFFF00')
        celula._tc.get_or_add_tcPr().append(shd)

    def tabela(cabecalho, larguras, linhas, alinhamentos):
        t = documento.add_table(rows=1, cols=len(cabecalho))
        t.style = 'Table Grid'
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for indice, linha_dados in enumerate([[(c, False) for c in cabecalho]] + linhas):
            row = t.rows[0] if indice == 0 else t.add_row()
            row.height, row.height_rule = Cm(0.6), WD_ROW_HEIGHT_RULE.AT_LEAST
            for celula, largura in zip(row.cells, larguras):
                celula.width = Cm(largura)
            juntar = len(linha_dados) == 1
            celulas = [row.cells[0].merge(row.cells[-1])] if juntar else row.cells
            for coluna, (celula, (texto, falta)) in enumerate(zip(celulas, linha_dados)):
                celula.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                p = celula.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if indice == 0 or juntar else alinhamentos[coluna]
                run = p.add_run(str(texto))
                run.bold = indice == 0
                if falta:
                    sombrear(celula)
        # Repete o cabeçalho nas páginas seguintes, como no anuário.
        tr_pr = t.rows[0]._tr.get_or_add_trPr()
        repetir = OxmlElement('w:tblHeader')
        repetir.set(qn('w:val'), 'true')
        tr_pr.append(repetir)
        return t

    esq, centro, just = WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.JUSTIFY

    paragrafo('1. ACONTECIMENTOS DE RELEVO NO PERÍODO', negrito=True, depois=6)
    for grupo in anuario['grupos']:
        paragrafo(f"{grupo['letra']} {grupo['titulo']}", negrito=True, recuo=0.75, antes=6, depois=6)
        linhas = [[
            (f"{c['numero']} {c['designacao']}".strip() if c['numero'] else f"(sem número) {c['designacao']}",
             not c['numero']),
            (c['inicio'] or AVISO_SEM_DATAS, not c['inicio']),
            (c['fim'] or AVISO_SEM_DATAS, not c['fim']),
            (c['total_formandos'], not c['total_formandos']),
        ] for c in grupo['cursos']] or [[(AVISO_SEM_CURSOS, True)]]
        tabela(('Curso', 'Data Início', 'Data Fim', 'Nº Instr.'), (9.2, 2.4, 2.4, 1.6), linhas,
               (esq, centro, centro, centro))

    paragrafo(f"{anuario['letra_turmas']} Constituição das turmas dos Cursos", negrito=True, recuo=0.75, antes=12, depois=6)
    if not anuario['cursos']:
        paragrafo(AVISO_SEM_CURSOS, falta=True, recuo=0.75)
    for curso in anuario['cursos']:
        paragrafo(curso['periodo'] or AVISO_SEM_DATAS, negrito=True, alinhamento=centro, antes=12, falta=not curso['periodo'])
        titulo = paragrafo(alinhamento=centro, depois=6)
        if curso['numero']:
            titulo.add_run(f"{curso['numero']} ").bold = True
        else:
            run = titulo.add_run('(sem número) ')
            run.bold, run.font.highlight_color = True, WD_COLOR_INDEX.YELLOW
        titulo.add_run(curso['designacao']).bold = True
        linhas = [[(f[campo] or AVISOS_FORMANDO[campo], campo in f['faltas'])
                   for campo in ('nim', 'posto', 'nome', 'unidade')] for f in curso['formandos']]
        tabela(('NIM', 'Posto', 'Nome', 'Unidade'), (2.4, 2.4, 7.0, 3.2),
               linhas or [[(AVISO_SEM_FORMANDOS if curso['em_curso'] else AVISO_NAO_EM_CURSO, True)]],
               (centro, centro, esq, centro))
        paragrafo('Descrição sumária do curso:', negrito=True, alinhamento=just, antes=6)
        for texto in curso['descricao'] or [AVISO_SEM_DESCRICAO]:
            paragrafo(texto, alinhamento=just, falta=not curso['descricao'])

    for seccao_manual in anuario['seccoes_manuais']:
        paragrafo(f"{seccao_manual['numero']} {seccao_manual['titulo']}", negrito=True, antes=18, depois=6)
        paragrafo(AVISO_SECCAO_MANUAL, alinhamento=just, recuo=0.75, falta=True)

    stream = BytesIO()
    documento.save(stream)
    resposta = HttpResponse(stream.getvalue(), content_type=(
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document'))
    resposta['Content-Disposition'] = content_disposition_header(True, f"ANUÁRIO {anuario['ano']} SecForm.docx")
    return resposta
