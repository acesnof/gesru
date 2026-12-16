from datetime import date, datetime, timezone as tz
from io import BytesIO
from types import SimpleNamespace
from unittest import mock

from django.template.loader import render_to_string
from django.test import SimpleTestCase
from django.urls import resolve, reverse

from modulos.gestao.services import anuario_secpes as an


def pessoa(**kw):
    base = {'pv_id': 1, 'nim': '01', 'posto': 'Ten', 'nome': 'Ana', 'categoria': 'Of', 'qp': True, 'arma': 'Tm',
            'rc': '', 'subunidade': '', 'colocacao': None, 'funcao': '', 'categoria_extenso': ''}
    base.update(kw)
    return base


def cargo(qop='07.02.22', referencia='03.01', orgao='COMANDO', superior=None, descricao='', nome_cargo='Comandante'):
    ref = SimpleNamespace(referencia=referencia, subunidade_orgao=orgao, referencia_superior=superior,
                          referencia_superior_id=1 if superior else None)
    return SimpleNamespace(qop=SimpleNamespace(referencia=qop, nome='REGIMENTO DE TRANSMISSÕES'), referencia=ref,
                           descricao_completa=descricao, cargo=nome_cargo)


class AnuarioSecPesTest(SimpleTestCase):
    def test_linha_do_quadro_pelo_cargo_qop_e_pela_colocacao(self):
        self.assertEqual(an.linha_quadro(pessoa(), [cargo(referencia='02.01')]), (0, 0))   # RTm EM
        self.assertEqual(an.linha_quadro(pessoa(), [cargo(referencia='04')]), (0, 1))      # CTGE
        self.assertEqual(an.linha_quadro(pessoa(), [cargo(qop='09.03.02', referencia='05.02')]), (1, 3))  # CTmAp
        colocacao = SimpleNamespace(cmd_seccmd=False, compge_cmd_seccmd=False, compge_pel1=False, compge_pel2=False,
                                    compge_pel3=True)
        self.assertEqual(an.linha_quadro(pessoa(subunidade='CompGE', colocacao=colocacao), []), (2, 3))
        colocacao.cmd_seccmd = True
        self.assertEqual(an.linha_quadro(pessoa(subunidade='CCS', colocacao=colocacao), []), (0, 0))
        self.assertIsNone(an.linha_quadro(pessoa(), []))

    def test_funcoes_juntam_funcao_acumulacoes_e_nomeacoes_sem_repetir(self):
        ccs = SimpleNamespace(subunidade_orgao='COMPANHIA DE COMANDO E SERVIÇOS', referencia_superior=None,
                              referencia_superior_id=None)
        cargos = [cargo(superior=ccs), cargo(descricao='Oficial de Segurança')]
        self.assertEqual(an.funcoes(pessoa(), cargos, ['Oficial de Segurança', 'POC Apoio Social']),
                         'Comandante – Companhia de Comando e Serviços; Oficial de Segurança; POC Apoio Social')
        self.assertEqual(an.funcoes(pessoa(funcao='Cmdt RTm'), [], []), 'Cmdt RTm')
        self.assertEqual(an.funcoes(pessoa(), [], []), '')

    def test_os_e_entidade_dos_louvores(self):
        self.assertEqual(an._os_louvor('242/24', date(2024, 12, 30)), '242/RTm/30-12-2024')
        self.assertEqual(an._os_louvor('OS14/26', date(2026, 1, 22)), '14/RTm/22-01-2026')
        self.assertEqual(an._os_louvor('29/EMGFA', date(2024, 7, 19)), '29/EMGFA de 19-07-2024')
        self.assertEqual(an._os_louvor('', date(2024, 7, 19)), '')
        louvor = SimpleNamespace(entidade=SimpleNamespace(abreviatura='COR'), louvor_fora_un=False, observacoes_fora_un='')
        self.assertEqual(an._entidade_louvor(louvor), 'Cmdt RTm')
        louvor = SimpleNamespace(entidade=SimpleNamespace(abreviatura='TGEN'), louvor_fora_un=True,
                                 observacoes_fora_un='MINUSCA')
        self.assertEqual(an._entidade_louvor(louvor), 'TGen MINUSCA')

    def test_identificacao_das_alteracoes_individuais(self):
        self.assertEqual(an._ler_identificacao('09357324 Furr RC JOAO PEDRO DA SILVA', {'RC', 'QP'}),
                         ('09357324', 'Furr', 'Joao Pedro da Silva'))
        self.assertEqual(an._ler_identificacao('', {'RC'}), ('', '', ''))

    def test_historico_valor_no_instante(self):
        instante = datetime(2024, 12, 31, 23, 59, tzinfo=tz.utc)
        entradas = [
            ('9', datetime(2019, 8, 7, tzinfo=tz.utc), {'posto_categoria_civil': ['None', 'TCor ']}),
            ('9', datetime(2024, 12, 30, tzinfo=tz.utc), {'posto_categoria_civil': ['TCor ', 'Cor ']}),
            ('5', datetime(2025, 3, 1, tzinfo=tz.utc), {'posto_categoria_civil': ['Maj ', '8']}),
        ]
        with mock.patch('auditlog.models.LogEntry.objects') as objetos, \
                mock.patch('django.contrib.contenttypes.models.ContentType.objects'):
            objetos.filter.return_value.order_by.return_value.values_list.return_value = entradas
            valores = an.valores_no_instante(object, ['posto_categoria_civil'], instante)
        self.assertEqual(valores, {('9', 'posto_categoria_civil'): 'Cor ', ('5', 'posto_categoria_civil'): 'Maj '})

    def test_quadro_soma_totais_e_cinzento_sem_civis(self):
        valores = [[[1, 2, 3, 4] for _ in u['linhas']] for u in an.ESTRUTURA]
        quadro, resumo = an._quadro('Existências', valores, lambda u: '')
        self.assertEqual([c['t'] for c in resumo['linhas'][0]], ['RTm - TOTAL', '11', '22', '33', '12'])
        self.assertEqual(resumo['linhas'][1][1]['t'], '78')
        btm = quadro['linhas'][5:]
        self.assertEqual(btm[1][-1]['cor'], an.CINZA)
        self.assertEqual(btm[1][-1]['rs'], 5)

    def test_pre_visualizacao_e_word_assinalam_faltas(self):
        blocos = [an.titulo('5. Justiça e Disciplina'),
                  an.tabela(('NIM', 'NOME'), (30, 70), [], vazio=an.AVISO_PUNICOES, vazio_falta=True),
                  an.texto('Nada a referir.')] + an._quadro('Quadro Orgânico',
                                                            [[[0] * 4 for _ in u['linhas']] for u in an.ESTRUTURA],
                                                            lambda u: f"QO nº {u['qop']}")
        anuario = {'ano': 2024, 'blocos': blocos, 'faltas': an.contar_faltas(blocos)}
        self.assertEqual(anuario['faltas'], 1)
        html = render_to_string('gestao/em/secpes/documentos/anuario.html',
                                {'anuario': anuario, 'anos': [2024], 'ano': 2024, 'url_word': '?ano=2024&export=docx'})
        self.assertIn('class="al-c falta"', html)
        self.assertIn('rowspan="5"', html)
        self.assertIn('id="modelo-folha"', html)
        self.assertIn('brasao_rt.png', html)
        self.assertIn('1 indicação sem informação no GesRUD', html)

        from docx import Document
        resposta = an.exportar_word(anuario)
        self.assertIn('SecPess.docx', resposta['Content-Disposition'])
        documento = Document(BytesIO(resposta.content))
        self.assertEqual(len(documento.tables), 3)
        self.assertIn(an.AVISO_PUNICOES, documento.tables[0].cell(1, 0).text)
        seccao = documento.sections[0]
        self.assertIn('NÃO CLASSIFICADO', seccao.header.tables[0].cell(0, 1).text)
        self.assertIn('w:drawing', seccao.header.tables[0].cell(0, 2)._tc.xml)  # brasão
        self.assertIn('PAGE', seccao.footer._element.xml)
        self.assertEqual(seccao.footer.paragraphs[-1].text, 'NÃO CLASSIFICADO')

    def test_existencias_contam_so_posicoes_ocupadas_por_ativos(self):
        lugares = [(SimpleNamespace(pk=1, **vars(cargo(referencia='02.01'))), 'Of'),     # RTm EM ocupado
                   (SimpleNamespace(pk=2, **vars(cargo(referencia='03.05'))), 'Pra'),    # RTm CCS vago
                   (SimpleNamespace(pk=3, **vars(cargo(referencia='03.05'))), 'Pra'),    # ocupante não Ativo
                   (SimpleNamespace(pk=4, **vars(cargo(referencia='03.06'))), 'Civil')]  # civil ocupado
        valores = an.contar_existencias(lugares, {1: 10, 3: 30, 4: 40}, {10, 40})
        self.assertEqual(valores[0], [[1, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 1]])
        self.assertEqual(sum(sum(l) for u in valores[1:] for l in u), 0)

    def test_existencias_listam_a_amarelo_ativos_sem_posicao_no_qop(self):
        pessoas = [pessoa(pv_id=1, nim='01'), pessoa(pv_id=2, nim='02', subunidade='CCS')]
        with mock.patch.object(an, 'lugares_quadro_organico', return_value=[]):
            blocos = an.seccao_existencias(pessoas, {1: [SimpleNamespace(pk=5)]})
        lista = blocos[-1]
        self.assertEqual(blocos[-2]['texto'], '1 pessoa Ativa sem posição atribuída no QOP (não contam nas existências):')
        self.assertEqual([c['t'] for c in lista['linhas'][0]], ['02', 'Ten', 'Ana', 'CCS'])
        self.assertTrue(all(c['cor'] == an.AMARELO for c in lista['linhas'][0]))
        self.assertEqual(an.contar_faltas(blocos), 1)
        with mock.patch.object(an, 'lugares_quadro_organico', return_value=[]):
            # Sem ninguém por atribuir, a secção acaba no total (sem lista a amarelo)
            self.assertTrue(an.seccao_existencias(pessoas[:1], {1: [SimpleNamespace(pk=5)]})[-1].get('espaco_antes'))

    def test_url(self):
        self.assertEqual(reverse('em_secpes_pessoal_anuarios'), '/gestao/em/secpes/pessoal/anuarios/')
        self.assertEqual(resolve('/gestao/em/secpes/pessoal/anuarios/').url_name, 'em_secpes_pessoal_anuarios')

    def test_anos_disponiveis(self):
        self.assertEqual(an.anos_disponiveis(2021), [2021, 2020, 2019])
