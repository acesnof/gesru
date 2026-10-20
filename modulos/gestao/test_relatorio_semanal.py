from datetime import date
from types import SimpleNamespace
from unittest.mock import patch

from django.template.loader import render_to_string
from django.test import SimpleTestCase

from modulos.gestao.services.relatorio_semanal import (
    CAMPOS_FORMANDO, contar_formandos, preparar_contagens, preparar_ferias,
)
from modulos.gestao.templatetags.custom_filters import data_curta_militar


def formando(user_id=1, categoria='Oficial', genero='M', **campos):
    dados = dict.fromkeys(CAMPOS_FORMANDO)
    dados.update({
        'formacao_em_curso_id': 1, 'user_id': user_id, 'aumento_abate': '',
        'user__pessoa_vinculada__genero__abreviatura': genero,
        'user__pessoa_vinculada_identificacao__categoria_militar__extenso': categoria,
    })
    dados.update(campos)
    return dados


def perfil(user_id=1, ueo='RTm', tpo=False, cfs=False):
    return {'user_id': user_id, 'ueo__abreviatura': ueo, 'tpo': tpo, 'cfs': cfs}


class RelatorioSemanalTests(SimpleTestCase):
    def test_perfis_repetidos_contam_por_coluna_mas_total_conta_inscricoes(self):
        resultado = contar_formandos([formando()], [perfil(tpo=True), perfil(ueo='EXT', cfs=True), perfil()])[1]
        self.assertEqual(resultado['total'], 1)
        self.assertEqual(resultado['ofi_mas_rtm'], 2)
        self.assertEqual(resultado['ofi_mas_ext'], 1)
        self.assertEqual(resultado['tpo'], 1)
        self.assertEqual(resultado['cfs'], 1)

    def test_abates_e_estado_nulo_nao_contam_e_aumento_conta(self):
        resultado = contar_formandos([
            formando(aumento_abate=estado) for estado in ('', 'Aumento', 'Abate', None)
        ], [perfil()])[1]
        self.assertEqual(resultado['total'], 2)
        self.assertEqual(resultado['ofi_mas_rtm'], 2)

    def test_sem_perfil_conta_no_total_e_ueo_nula_conta_como_externa(self):
        resultado = contar_formandos([formando(), formando(user_id=2)], [perfil(ueo=None)])[1]
        self.assertEqual(resultado['total'], 2)
        self.assertEqual(resultado['ofi_mas_ext'], 1)

    def test_preserva_coluna_f_dos_oficiais_e_sargentos_nao_vinculados(self):
        for categoria, chave in (('Oficial', 'ofi'), ('Sargento', 'sar')):
            with self.subTest(categoria=categoria):
                dados = formando(user_id=None, genero=None, categoria=None, **{
                    'user_nao_vinculado__genero__abreviatura': 'M',
                    'user_nao_vinculado__categoria_militar__extenso': categoria,
                })
                resultado = contar_formandos([dados], [perfil(user_id=None, tpo=True)])[1]
                self.assertEqual(resultado[f'{chave}_mas_ext'], 1)
                self.assertEqual(resultado[f'{chave}_fem_ext'], 1)
                self.assertEqual(resultado['total'], 1)
                self.assertEqual(resultado['tpo'], 1)

    def test_civil_pode_contar_tambem_na_categoria_militar(self):
        dados = formando(**{'user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral': 'Civil'})
        resultado = contar_formandos([dados], [perfil()])[1]
        self.assertEqual(resultado['civis_mas_rtm'], 1)
        self.assertEqual(resultado['ofi_mas_rtm'], 1)
        self.assertEqual(resultado['total'], 1)

    def test_resumo_preserva_civis_alojados_e_alimentacao_civil_a_zero(self):
        curso = SimpleNamespace(id=1, pfa=SimpleNamespace(data_inicio=date(2026, 10, 1), efetivo_max=99))
        futuro = SimpleNamespace(id=2, pfa=SimpleNamespace(data_inicio=date(2026, 11, 1), efetivo_max=7))
        dados = formando(categoria=None, **{'user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral': 'Civil'})
        with patch('modulos.gestao.services.relatorio_semanal.FormandosFormacaoEmCurso.objects.filter') as formandos, \
                patch('modulos.gestao.services.relatorio_semanal.FormandosPerfil.objects.filter') as perfis:
            formandos.return_value.order_by.return_value.values.return_value = [dados]
            perfis.return_value.order_by.return_value.values.return_value = [perfil(ueo='EXT')]
            resumo = preparar_contagens([curso], [curso, futuro], date(2026, 10, 20))
        self.assertEqual(resumo['tot_form_tot'], 1)
        self.assertEqual(resumo['alojam_form_tot'], 1)
        self.assertEqual(resumo['aloj_civ_mas_ext'], 1)
        self.assertEqual(resumo['alim_civ_ext'], 0)
        self.assertEqual(resumo['aloj_max'], 8)
        self.assertEqual(len(curso.relatorio_celulas), 16)
        self.assertEqual([c['valor'] for c in curso.relatorio_celulas][-4:], [0, 0, 1, 0])

    def test_ferias_preservam_prioridade_dos_limites_da_semana(self):
        segunda, sexta = date(2026, 10, 19), date(2026, 10, 23)
        for inicio, fim, inclui, completa in (
            (18, 24, True, True), (19, 23, True, False),
            (19, 24, True, False), (18, 23, True, False),
            (20, 22, True, False), (24, 25, False, False),
        ):
            with self.subTest(inicio=inicio, fim=fim):
                periodo = SimpleNamespace(data_inicio=date(2026, 10, inicio), data_fim=date(2026, 10, fim))
                observacoes, resultado = preparar_ferias([periodo], segunda, sexta)
                self.assertEqual(bool(observacoes), inclui)
                self.assertEqual(resultado, completa)

    def test_data_preserva_abreviaturas_e_dec_sem_depender_do_locale_do_sistema(self):
        for mes, nome in enumerate(('Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dec'), 1):
            self.assertEqual(data_curta_militar(date(2026, mes, 15)), f'15{nome}26')
        self.assertEqual(data_curta_militar(None), '')

    def test_template_entrega_totais_sem_javascript_de_contagem(self):
        html = render_to_string('gestao/em/secform/documentos/relatorio_semanal.html', {
            'resumo': {'tot_form_tot': 42}, 'semana_completa': True,
            'data_seg': date(2026, 12, 21), 'data_sex': date(2026, 12, 25),
        })
        self.assertIn('id="tot_form_tot">42</span>', html)
        self.assertIn('tbx semana-completa', html)
        self.assertIn('21DEC26', html)
        self.assertNotIn('parseFloat', html)
        self.assertNotIn('nr_formandos_', html)
        self.assertEqual(html.count(".datetimepicker({"), 1)
        self.assertEqual(html.count('class="report-summary"'), 2)
