import json
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from django.template.loader import get_template, render_to_string
from django.test import RequestFactory, SimpleTestCase
from django.urls import reverse

from modulos.gestao.v_views import views_em_secpes as views


class SeparadoresSIGTests(SimpleTestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.view = views.em_secpes_licencas_sig_separadores.__wrapped__.__wrapped__

    def post(self, data):
        return self.view(self.factory.post('/', data))

    def test_nome_obrigatorio_e_limite(self):
        for nome in ('', '   ', 'a' * 51):
            response = self.post({'nome': nome, 'artigos': ['1']})
            self.assertEqual(response.status_code, 400)

    def test_exige_artigos_validos(self):
        for artigos in ([], ['abc']):
            response = self.post({'nome': 'Férias', 'artigos': artigos})
            self.assertEqual(response.status_code, 400)
        with patch.object(views.ArtigosPassaportes.objects, 'filter', return_value=[]):
            self.assertEqual(self.post({'nome': 'Férias', 'artigos': ['999']}).status_code, 400)

    def test_criar_e_editar_apenas_configuracao(self):
        artigo = SimpleNamespace(pk=1)
        separador = MagicMock(pk=12)
        for editar in (False, True):
            with (patch.object(views.ArtigosPassaportes.objects, 'filter', return_value=[artigo]),
                  patch.object(views, 'SeparadorLicencasSIG', return_value=separador),
                  patch.object(views, 'get_object_or_404', return_value=separador),
                  patch.object(views.transaction, 'atomic')):
                response = self.post({'id': '12' if editar else '', 'nome': ' ' + 'a' * 50 + ' ',
                                      'indicacao': ' Código SIG: 1001 Civis 1002 Militares ', 'artigos': ['1']})
            self.assertEqual(json.loads(response.content), {'ok': True, 'id': 12})
            self.assertEqual(separador.nome, 'a' * 50)
            self.assertEqual(separador.indicacao, 'Código SIG: 1001 Civis 1002 Militares')
            separador.artigos.set.assert_called_with([artigo])

    def test_apagar_nao_altera_licencas(self):
        separador = MagicMock()
        with (patch.object(views, 'get_object_or_404', return_value=separador),
              patch.object(views.PessoaVinculadaSituacaoDiariaIndividual, 'save') as save):
            response = self.post({'id': '12', 'acao': 'apagar'})
        self.assertTrue(json.loads(response.content)['ok'])
        separador.delete.assert_called_once_with()
        save.assert_not_called()

    def test_filtro_por_ids_sem_restricao_a_ferias(self):
        sql, params = views._query_base_licencas_sig(2026, [111, 222]).query.sql_with_params()
        self.assertIn(111, params)
        self.assertIn(222, params)
        self.assertNotIn('FAAM', params)
        self.assertIn('artigo_id', sql)
        self.assertIn('NOT', sql)
        self.assertIn('verificacao', sql)

    def test_sem_separadores_lista_vazia(self):
        with patch.object(views.SeparadorLicencasSIG.objects, 'all', return_value=[]):
            context = views._contexto_licencas_sig(self.factory.get('/'))
        self.assertIsNone(context['separador_sig'])
        self.assertEqual(context['licencas_sig'], [])
        self.assertEqual(context['nr_licencas_ferias'], 0)

    def test_modal_escapa_texto_e_mantem_selecao(self):
        artigo = SimpleNamespace(pk=1, codigo_artigo='ABC', artigo='<script>alert(1)</script>',
                                 aplicavel_a='Civis', tipo='Licença', anulado=False)
        html = render_to_string('gestao/em/secpes/pessoal/controlo/licencas/modals/_modal_sig_separadores.html',
                                {'artigos': [artigo], 'selecionados': {1}})
        self.assertIn('sig-artigo-selecionado', html)
        self.assertIn('checked', html)
        self.assertNotIn('<script>', html)
        get_template('gestao/em/secpes/pessoal/controlo/licencas/sig.html')
        self.assertTrue(reverse('em_secpes_licencas_sig_separadores'))
