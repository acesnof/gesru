from datetime import date
from io import BytesIO
from types import SimpleNamespace

from django.template.loader import render_to_string
from django.test import SimpleTestCase
from django.urls import resolve, reverse

from modulos.gestao.services.anuario_secform import (
    AVISO_NAO_EM_CURSO, AVISO_SECCAO_MANUAL, AVISO_SEM_CURSOS, AVISO_SEM_FORMANDOS,
    data_anuario, exportar_word, montar_anuario, nome_proprio, numero_curso,
)

CONTINUA, INICIAL, PROGRESSAO = (SimpleNamespace(pk=pk, nome=nome) for pk, nome in (
    (1, 'Cursos de Formação Contínua'), (2, 'Cursos de Formação Inicial'), (3, 'Cursos de Progressão na Carreira')))
ENQUADRAMENTOS = [CONTINUA, INICIAL, PROGRESSAO]


def curso(designacao='Curso IT-Essentials', enquadramentos=(1,), formandos=None, descricao=('Texto.',),
          numero='01', inicio='04Jan24', fim='31Jan24', em_curso=True):
    formandos = [{'nim': '1', 'posto': 'Ten', 'nome': 'Ana', 'unidade': 'RTm', 'faltas': []}] if formandos is None else formandos
    return {'id': 1, 'numero': numero, 'designacao': designacao, 'inicio': inicio, 'fim': fim,
            'periodo': f'{inicio} a {fim}' if inicio and fim else '', 'enquadramentos': set(enquadramentos), 'em_curso': em_curso,
            'formandos': formandos, 'total_formandos': len(formandos), 'descricao': list(descricao)}


class AnuarioSecFormTests(SimpleTestCase):
    def test_formatos_do_modelo(self):
        self.assertEqual(data_anuario(date(2024, 1, 4)), '04Jan24')
        self.assertEqual(data_anuario(date(2024, 12, 2)), '02Dec24')
        self.assertEqual(data_anuario(None), '')
        self.assertEqual(numero_curso('4'), '04')
        self.assertEqual(numero_curso('A1'), 'A1')
        self.assertEqual(nome_proprio('JOÃO  DA SILVA-COSTA E SOUSA'), 'João da Silva-Costa e Sousa')

    def test_curso_aparece_em_todos_os_enquadramentos_e_sem_enquadramento_fica_de_fora(self):
        cursos = [curso(), curso('Curso de Promoção a Cabo', enquadramentos=(1, 3), formandos=[], em_curso=False),
                  curso('RCE', enquadramentos=(), descricao=(), numero='')]
        anuario = montar_anuario(2024, cursos, ENQUADRAMENTOS)
        self.assertEqual([(g['letra'], g['titulo'], [c['designacao'] for c in g['cursos']]) for g in anuario['grupos']], [
            ('a.', 'Cursos de Formação Contínua', ['Curso IT-Essentials', 'Curso de Promoção a Cabo']),
            ('b.', 'Cursos de Formação Inicial', []),
            ('c.', 'Cursos de Progressão na Carreira', ['Curso de Promoção a Cabo'])])
        # Nas turmas, cada curso uma só vez; o RCE (sem enquadramento) não entra no anuário.
        self.assertEqual([c['designacao'] for c in anuario['cursos']], ['Curso IT-Essentials', 'Curso de Promoção a Cabo'])
        self.assertEqual(anuario['letra_turmas'], 'd.')
        # promoção sem formandos + formação inicial vazia + 2 secções manuais
        self.assertEqual(anuario['faltas'], 4)

    def test_pre_visualizacao_assinala_faltas_a_amarelo(self):
        sem_unidade = {'nim': '1', 'posto': 'Ten', 'nome': 'Ana', 'unidade': '', 'faltas': ['unidade']}
        anuario = montar_anuario(2024, [curso(formandos=[sem_unidade]), curso('Outro', formandos=[]),
                                         curso('PFA', formandos=[], em_curso=False)], ENQUADRAMENTOS)
        html = render_to_string('gestao/em/secform/documentos/anuario.html',
                                {'anuario': anuario, 'anos': [2024], 'ano': 2024, 'url_word': '?ano=2024&export=docx'})
        self.assertIn('1. ACONTECIMENTOS DE RELEVO NO PERÍODO', html)
        self.assertIn('<td class="falta">Sem unidade</td>', html)
        self.assertIn(AVISO_SEM_FORMANDOS, html)
        self.assertIn(AVISO_NAO_EM_CURSO, html)
        self.assertIn('d. Constituição das turmas dos Cursos', html)
        self.assertIn(AVISO_SEM_CURSOS, html)  # nenhum curso de formação inicial
        self.assertIn(AVISO_SECCAO_MANUAL, html)
        self.assertIn('?ano=2024&amp;export=docx', html)

    def test_word_segue_o_modelo(self):
        from docx import Document
        resposta = exportar_word(montar_anuario(2024, [curso()], ENQUADRAMENTOS))
        self.assertIn('ANU%C3%81RIO%202024%20SecForm.docx', resposta['Content-Disposition'])
        documento = Document(BytesIO(resposta.content))
        textos = [p.text for p in documento.paragraphs]
        self.assertEqual(textos[0], '1. ACONTECIMENTOS DE RELEVO NO PERÍODO')
        self.assertIn('2. MANUAIS, REGULAMENTOS E OUTRAS PUBLICAÇÕES', textos)
        self.assertIn('3. DIVERSOS', textos)
        tabela = documento.tables[0]
        self.assertEqual([c.text for c in tabela.rows[0].cells], ['Curso', 'Data Início', 'Data Fim', 'Nº Instr.'])
        self.assertEqual([c.text for c in tabela.rows[1].cells], ['01 Curso IT-Essentials', '04Jan24', '31Jan24', '1'])
        self.assertIn('w:fill="FFFF00"', documento.tables[1]._tbl.xml)  # formação inicial sem cursos
        self.assertAlmostEqual(documento.sections[0].left_margin.cm, 2, places=1)
        self.assertIn('NÃO CLASSIFICADO', documento.sections[0].header.tables[0].cell(0, 1).text)

    def test_url(self):
        self.assertEqual(reverse('em_secform_anuarios'), '/gestao/em/secform/anuarios/')
        self.assertEqual(resolve('/gestao/em/secform/anuarios/').url_name, 'em_secform_anuarios')


class EnquadramentoMigracaoTests(SimpleTestCase):
    def test_designacoes_do_anuario_2024_coincidem_apesar_de_travessoes_e_espacos(self):
        from importlib import import_module
        migracao = import_module('modulos.pessoas.vinculadas.migrations.0360_oferta_formativa_enquadramento_dados')
        atribuicoes = {migracao.normalizar(d): e for d, e in migracao.ATRIBUICOES.items()}
        self.assertEqual(atribuicoes[migracao.normalizar('Curso Cisco Certified Network Associate -  Routing & Switching')],
                         (migracao.CONTINUA,))
        self.assertEqual(atribuicoes[migracao.normalizar('Curso Microsoft Technology Associate – Windows Server')],
                         (migracao.CONTINUA,))
        self.assertEqual(atribuicoes[migracao.normalizar('Curso de Promoção a Cabo')],
                         (migracao.CONTINUA, migracao.PROGRESSAO))
