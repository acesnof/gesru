import json
from datetime import datetime
from types import SimpleNamespace
from contextlib import nullcontext
from unittest.mock import Mock, patch

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.http import Http404
from django.template.loader import get_template, render_to_string
from django.test import RequestFactory, SimpleTestCase
from django.test import override_settings
from django.urls import resolve, reverse

from modulos.gestao.v_views import views_ai, views_ccs_gestao_efetivos as views
from modulos.gestao.v_views import (
    views_compge_gestao_efetivos, views_btm_ccs_gestao_efetivos,
    views_btm_ctm_gestao_efetivos, views_btm_ctmap_gestao_efetivos,
)
from modulos.pessoas.vinculadas.models import PessoaVinculadaPedidosAutorizacao


class GestaoAutorizacoesTests(SimpleTestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.user = User(pk=1, username='secretaria')

    @override_settings(ALLOWED_HOSTS=['testserver'])
    def test_subunidades_usam_configuracao_propria_e_rotas_protegidas(self):
        for modulo, chave, subunidade in (
            (views_compge_gestao_efetivos, 'compge', 'CompGE'),
            (views_btm_ccs_gestao_efetivos, 'btm_ccs', 'BTm/CCS'),
            (views_btm_ctm_gestao_efetivos, 'btm_ctm', 'BTm/CTm'),
            (views_btm_ctmap_gestao_efetivos, 'btm_ctmap', 'BTm/CTmAp'),
        ):
            with self.subTest(subunidade=subunidade):
                nome = f'{chave}_secretaria_gestao_autorizacoes'
                view = getattr(modulo, nome)
                self.assertEqual(resolve(reverse(nome)).func, view)
                for acao in ('adicionar', 'editar', 'apagar'):
                    kwargs = {} if acao == 'adicionar' else {'pk': 12}
                    route = resolve(reverse(f'{chave}_secretaria_autorizacao_{acao}', kwargs=kwargs))
                    self.assertEqual(route.func, view)
                    self.assertEqual(route.kwargs['acao'], acao)
                request = self.factory.get(reverse(nome))
                request.user = Mock(is_authenticated=True)
                request.user.groups.filter.return_value = []
                with patch.object(modulo, '_gestao_autorizacoes_common') as comum:
                    self.assertEqual(view(request).status_code, 302)
                    comum.assert_not_called()
                    request.user.groups.filter.return_value = [True]
                    view(request, acao='editar', pk=12)
                    config = comum.call_args.args[1]
                    self.assertEqual(config['subunidades'], [subunidade])
                    self.assertEqual(config['base_url_gestao'], '/gestao/' + chave.replace('_', '/') + '/secretaria')
                    self.assertEqual(comum.call_args.kwargs, {'acao': 'editar', 'pk': 12})

    def executar_gestao(self, acao, pedido, method='post'):
        request = getattr(self.factory, method)('/')
        request.user = self.user
        with patch.object(views, 'PessoaVinculada') as pessoas, \
                patch.object(views, 'PessoaVinculadaPedidosAutorizacao') as pedidos, \
                patch.object(views.transaction, 'atomic', return_value=nullcontext()), \
                patch.object(views, 'get_object_or_404', return_value=pedido):
            response = views.ccs_secretaria_gestao_autorizacoes.__wrapped__.__wrapped__(
                request, acao=acao, pk=12,
            )
            filtro = pessoas.objects.filter.call_args.kwargs
            self.assertEqual(filtro['user__pessoa_vinculada_colocacao__subunidade__abreviatura__in'], ['CCS'])
            self.assertIn('quem_pede_autorizacao_id__in', pedidos.objects.filter.call_args.kwargs)
            return response

    def test_pedidos_decididos_bloqueiam_edicao_e_eliminacao(self):
        for estado in ('aprovado', 'recusado'):
            for acao in ('editar', 'apagar'):
                with self.subTest(estado=estado, acao=acao):
                    pedido = Mock(pode_ser_alterado=False, estado=estado)
                    response = self.executar_gestao(acao, pedido)
                    self.assertEqual(response.status_code, 403)
                    pedido.delete.assert_not_called()
                    pedido.save.assert_not_called()

    @override_settings(ALLOWED_HOSTS=['testserver'])
    def test_militar_sem_permissao_de_secretaria_nao_acede(self):
        request = self.factory.post('/')
        request.user = Mock(is_authenticated=True)
        request.user.groups.filter.return_value = []
        response = views.ccs_secretaria_gestao_autorizacoes(request, acao='apagar', pk=12)
        self.assertEqual(response.status_code, 302)
        self.assertIn('/acesso_negado/', response.url)

    def test_elimina_pendente_mas_nunca_por_get(self):
        pedido = Mock(pode_ser_alterado=True)
        self.assertEqual(self.executar_gestao('apagar', pedido).status_code, 200)
        pedido.delete.assert_called_once()
        pedido.reset_mock()
        self.assertEqual(self.executar_gestao('apagar', pedido, 'get').status_code, 405)
        pedido.delete.assert_not_called()

    def test_modelo_protege_tambem_pedido_recusado(self):
        pedido = PessoaVinculadaPedidosAutorizacao(pk=12, estado='recusado')
        with self.assertRaises(ValidationError):
            pedido.delete()
        with patch.object(PessoaVinculadaPedidosAutorizacao.objects, 'filter') as filtro:
            filtro.return_value.first.return_value = pedido
            with self.assertRaises(ValidationError):
                pedido.save()

    def test_aprovador_retira_decisao_e_limpa_metadados(self):
        request = self.factory.post('/', {'decisao': 'pendente'})
        request.user = self.user
        pedido = Mock(estado='aprovado')
        with patch.object(views_ai.transaction, 'atomic', return_value=nullcontext()), \
                patch.object(views_ai, 'get_object_or_404', return_value=pedido) as obter:
            response = views_ai.area_individual_pedido_autorizacao_decidir.__wrapped__(request, pk=12)
        self.assertTrue(json.loads(response.content)['success'])
        self.assertEqual(obter.call_args.kwargs['quem_autoriza'], self.user)
        self.assertEqual(pedido.estado, 'pendente')
        self.assertIsNone(pedido.decidido_por)
        self.assertIsNone(pedido.decidido_em)
        self.assertIsNone(pedido.observacoes_decisao)
        self.assertTrue(pedido.save.call_args.kwargs['alteracao_decisao'])

    def test_outro_utilizador_nao_pode_retirar_decisao(self):
        request = self.factory.post('/', {'decisao': 'pendente'})
        request.user = self.user
        with patch.object(views_ai.transaction, 'atomic', return_value=nullcontext()), \
                patch.object(views_ai, 'get_object_or_404', side_effect=Http404) as obter:
            with self.assertRaises(Http404):
                views_ai.area_individual_pedido_autorizacao_decidir.__wrapped__(request, pk=12)
        self.assertEqual(obter.call_args.kwargs['quem_autoriza'], self.user)

    def test_rotas_e_templates(self):
        for nome, kwargs in (
            ('ccs_secretaria_gestao_autorizacoes', {}),
            ('ccs_secretaria_autorizacao_adicionar', {}),
            ('ccs_secretaria_autorizacao_editar', {'pk': 12}),
            ('ccs_secretaria_autorizacao_apagar', {'pk': 12}),
        ):
            self.assertEqual(resolve(reverse(nome, kwargs=kwargs)).func, views.ccs_secretaria_gestao_autorizacoes)
        for nome in (
            'gestao/comum/gestao_efetivos/gestao_autorizacoes/index.html',
            'gestao/ai/gestao/pedidos_autorizacao/_form.html',
            'gestao/ai/gestao/pedidos_autorizacao/index.html',
            'gestao/ai/gestao/pedidos_autorizacao/_estilos.html',
        ):
            get_template(nome)

    def test_identificacao_so_aparece_quando_outro_utilizador_submete(self):
        autor = SimpleNamespace(
            username='19647218',
            pessoa_vinculada=SimpleNamespace(nim_posto_forma_arma_nome='19647218 Ten RC RAFAEL PINTO'),
        )
        for autor_id, esperado in ((1, False), (2, True), (None, False)):
            with self.subTest(autor_id=autor_id):
                pedido = SimpleNamespace(
                    criado_em=datetime(2026, 10, 11, 15, 52),
                    criado_por=autor, criado_por_id=autor_id, quem_pede_autorizacao_id=1,
                )
                texto = render_to_string(
                    'gestao/comum/gestao_efetivos/gestao_autorizacoes/_requerido_em.html',
                    {'pedido': pedido},
                ).strip()
                self.assertEqual(texto, 'Requerido em 11/10/2026 15:52' + (
                    ' por 19647218 Ten RC RAFAEL PINTO' if esperado else ''
                ))

    def test_secretaria_regista_autor_na_criacao_e_preserva_na_edicao(self):
        for editar in (False, True):
            with self.subTest(editar=editar):
                autor_original = User(pk=2, username='autor_original')
                objeto = Mock(criado_por=autor_original, pode_ser_alterado=True)
                request = self.factory.post('/')
                request.user = self.user
                with patch.object(views, 'PessoaVinculada'), \
                        patch.object(views, 'PessoaVinculadaPedidosAutorizacao'), \
                        patch.object(views.transaction, 'atomic', return_value=nullcontext()), \
                        patch.object(views, 'get_object_or_404', return_value=objeto), \
                        patch.object(views, 'SubunidadePedidoAutorizacaoForm') as formulario:
                    formulario.return_value.is_valid.return_value = True
                    formulario.return_value.save.return_value = objeto
                    response = views.ccs_secretaria_gestao_autorizacoes.__wrapped__.__wrapped__(
                        request, acao='editar' if editar else 'adicionar', pk=12 if editar else None,
                    )
                self.assertTrue(json.loads(response.content)['success'])
                self.assertEqual(objeto.criado_por, autor_original if editar else self.user)
                objeto.save.assert_called_once()

    def test_pedido_proprio_regista_o_proprio_como_autor(self):
        request = self.factory.post('/')
        request.user = self.user
        objeto = Mock()
        with patch.object(views_ai, 'PessoaVinculadaPedidoAutorizacaoForm') as formulario:
            formulario.return_value.is_valid.return_value = True
            formulario.return_value.save.return_value = objeto
            views_ai._pedido_form_json(request)
        self.assertEqual(objeto.criado_por, self.user)
        self.assertEqual(objeto.quem_pede_autorizacao, self.user)
