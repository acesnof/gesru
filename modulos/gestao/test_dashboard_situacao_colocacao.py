import inspect
import json
from importlib import import_module

from django.test import RequestFactory

from modulos.pessoas.vinculadas.models import PessoaVinculada
from modulos.pessoas.vinculadas.test_situacao_colocacao import SituacaoColocacaoTests
from modulos.administracao.models import SituacoesAtuais


class DashboardSituacaoColocacaoTests(SituacaoColocacaoTests):
    dashboards = ('em_secpes', 'ccs', 'btm_ccs', 'btm_ctm', 'btm_ctmap', 'btm')

    def setUp(self):
        super().setUp()
        PessoaVinculada.objects.create(user_id=self.identificacao.user_id, nome='Teste')

    def gravar(self, dashboard, tipo, valor):
        module = import_module(f'modulos.gestao.v_views.views_{dashboard}_dashboard')
        request = RequestFactory().post('/', {
            'tipo': tipo, 'origem': 'verificacoes', 'valor_id': str(valor),
            'user_ids[]': [self.identificacao.user_id],
        })
        response = inspect.unwrap(module.ajax_dashboard_alteracao_massa_gravar)(request)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(json.loads(response.content)['success'])

    def restaurar(self):
        self.identificacao.situacao_atual = self.ativo
        self.identificacao.save()
        self.colocacao.refresh_from_db()
        self.colocacao.subunidade = self.subunidade
        from datetime import date
        self.colocacao.data_colocacao_subunidade = date(2026, 1, 1)
        self.colocacao.save()

    def test_situacao_em_massa_limpa_subunidade_nos_seis_dashboards(self):
        reserva = SituacoesAtuais.objects.create(situacao_atual='Reserva')
        for dashboard in self.dashboards:
            with self.subTest(dashboard=dashboard):
                self.restaurar()
                self.gravar(dashboard, 'situacao', reserva.pk)
                self.colocacao.refresh_from_db()
                self.identificacao.refresh_from_db()
                self.assertIsNone(self.colocacao.subunidade_id)
                self.assertIsNone(self.colocacao.data_colocacao_subunidade)
                self.assertEqual(self.identificacao.situacao_atual_id, reserva.pk)

    def test_retirar_subunidade_em_massa_transfere_nos_seis_dashboards(self):
        for dashboard in self.dashboards:
            with self.subTest(dashboard=dashboard):
                self.restaurar()
                self.gravar(dashboard, 'subunidade', 0)
                self.colocacao.refresh_from_db()
                self.identificacao.refresh_from_db()
                self.assertIsNone(self.colocacao.subunidade_id)
                self.assertIsNone(self.colocacao.data_colocacao_subunidade)
                self.assertEqual(self.identificacao.situacao_atual.situacao_atual, 'Transferido')
