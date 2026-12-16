"""Menção Honrosa pela conclusão de formação académica.

Parte do modelo Word da Secção de Pessoal (modelos/mencao_honrosa.docx: fundo, cabeçalho, texto e
formatação) e só substitui os campos entre parênteses retos.
"""
import re
from io import BytesIO
from pathlib import Path

from django.utils import timezone
from docx import Document

from modulos.administracao.models import EntidadeAssinaCertificados

MODELO = Path(__file__).resolve().parent / 'modelos' / 'mencao_honrosa.docx'

MESES = ('janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho',
         'agosto', 'setembro', 'outubro', 'novembro', 'dezembro')

GRAUS = {
    'BACHARELATO': 'Bacharelato',
    'LICENCIATURA': 'Licenciatura',
    'PÓS-GRADUAÇÃO': 'Pós-Graduação',
    'MESTRADO': 'Mestrado',
    'DOUTORAMENTO': 'Doutoramento',
}


def _designacao_curso(pessoa):
    """'Licenciatura em Direito' a partir das habilitações e do curso (ou da área)."""
    formacao = getattr(pessoa.user, 'pessoa_vinculada_formacao_academica', None)
    habilitacao = (getattr(formacao, 'habilitacoes_literarias', '') or '').strip()
    grau = GRAUS.get(habilitacao, habilitacao.capitalize())
    curso = (getattr(formacao, 'curso', '') or getattr(formacao, 'area', '') or '').strip()
    return ' em '.join(parte for parte in (grau, curso) if parte)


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
            return entidade.entidade_que_assina or 'O COMANDANTE', nome or '', posto or ''
    return entidade.entidade_que_assina or 'O COMANDANTE', '', ''


def _substituir(paragrafo, antigo, novo):
    """Substitui texto num parágrafo mesmo quando o Word o partiu por vários runs (mantém a formatação do 1.º)."""
    desde = 0
    while True:
        runs = paragrafo.runs
        texto = ''.join(run.text for run in runs)
        inicio = texto.find(antigo, desde)
        if inicio < 0:
            return
        desde = inicio + len(novo)
        fim = inicio + len(antigo)
        posicao = 0
        primeiro = True
        for run in runs:
            run_inicio, run_fim = posicao, posicao + len(run.text)
            posicao = run_fim
            if run_fim <= inicio or run_inicio >= fim:
                continue
            antes = run.text[:max(0, inicio - run_inicio)]
            depois = run.text[max(0, fim - run_inicio):] if run_fim > fim else ''
            run.text = antes + (novo if primeiro else '') + depois
            primeiro = False


def nome_ficheiro(pessoa):
    """'Menção Honrosa - 04054220 Alf RC HENRIQUE DE MATOS FREITAS DO AMARAL.docx'"""
    identificacao = re.sub(r'[\\/:*?"<>|]+', ' ', pessoa.nim_posto_forma_arma_nome_completo).strip()
    return f'Menção Honrosa - {identificacao}.docx'


def gerar_mencao_honrosa(pessoa):
    """Devolve o .docx (bytes) da Menção Honrosa de uma pessoa, datado de hoje."""
    feminino = getattr(pessoa.genero, 'extenso', '') == 'Feminino'
    entidade, assinante, posto_assinante = assinatura_certificados()
    hoje = timezone.localdate()
    posto_nome = pessoa._juntar(pessoa._posto(), pessoa._forma_ou_arma(), pessoa.nome or '')
    substituicoes = [
        # A ordem importa: os campos mais longos primeiro
        ('Ao [NIM / POSTO / REGIME / NOME COMPLETO]',
         ('À ' if feminino else 'Ao ') + pessoa.nim_posto_forma_arma_nome_completo),
        ('[POSTO / REGIME / PRIMEIRO E ULTIMO NOME]', pessoa.posto_forma_arma_primeiro_e_ultimo_nome),
        ('[POSTO / REGIME / NOME COMPLETO]', posto_nome),
        ('[DESIGNAÇÃO DO CURSO]', _designacao_curso(pessoa)),
        ('[DIA] de [MÊS] de [ANO]', f'{hoje.day} de {MESES[hoje.month - 1]} de {hoje.year}'),
        ('O COMANDANTE', entidade),
        ('[NOME COMPLETO DO COMANDANTE]', assinante),
        ('[POSTO E ESPECIALIDADE]', posto_assinante),
    ]
    if feminino:
        substituicoes += [
            ('se distingue o militar', 'se distingue a militar'),
            ('considero o militar', 'considero a militar'),
            (' merecedor desta', ' merecedora desta'),
        ]

    documento = Document(MODELO)
    for paragrafo in documento.paragraphs:
        for antigo, novo in substituicoes:
            _substituir(paragrafo, antigo, novo)

    saida = BytesIO()
    documento.save(saida)
    return saida.getvalue()
