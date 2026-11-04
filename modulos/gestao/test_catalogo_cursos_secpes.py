import json
from contextlib import nullcontext
from types import SimpleNamespace
from unittest.mock import Mock, patch

from django.contrib.auth.models import AnonymousUser
from django.http import Http404
from django.template.loader import get_template
from django.test import RequestFactory, SimpleTestCase
from django.urls import reverse

from modulos.administracao.models import Cursos
from modulos.gestao.v_views import views_em_secpes as views
from modulos.gestao.v_views import views_em_secpes_catalogos as catalogos


class CatalogoCursosSecpesTests(SimpleTestCase):
    prefixo = 'em_secpes_administracao_dados_aplicacao_cursos'

    def setUp(self):
        self.factory = RequestFactory()
        self.user = Mock(is_authenticated=True)
        self.user.groups.filter.return_value = [True]

    def request(self, method='get', data=None, user=None):
        request = getattr(self.factory, method)(reverse(self.prefixo), data or {})
        request.user = user if user is not None else self.user
        return request

    def test_rotas_e_template(self):
        for sufixo in ('_editar', '_eliminar'):
            self.assertIn('/7/', reverse(self.prefixo + sufixo, kwargs={'pk': 7}))
        self.assertTrue(reverse(self.prefixo + '_criar').endswith('/criar/'))
        get_template('gestao/em/secpes/pessoal/administracao/dados_aplicacao/cursos.html')

    def test_feriados_excluidos_em_todas_as_operacoes(self):
        for view, method, kwargs in (
            (catalogos.em_secpes_administracao_catalogo_lista, 'get', {}),
            (catalogos.em_secpes_administracao_catalogo_formulario, 'get', {}),
            (catalogos.em_secpes_administracao_catalogo_formulario, 'post', {}),
            (catalogos.em_secpes_administracao_catalogo_eliminar, 'post', {'pk': 1}),
        ):
            with self.assertRaises(Http404):
                view(self.request(method), slug='feriados', **kwargs)

    def test_catalogos_da_administracao_disponiveis_exceto_geral(self):
        for slug, config in views.CATALOGOS.items():
            if config.grupo != 'Geral':
                self.assertEqual(catalogos._obter_catalogo_ou_404(slug), config)
                self.assertIn('/secpes/', reverse(
                    'em_secpes_administracao_catalogo_lista', kwargs={'slug': slug}))

    def test_pagina_lista_catalogos_sem_geral(self):
        from contextlib import ExitStack
        with ExitStack() as stack:
            for config in views.CATALOGOS.values():
                stack.enter_context(patch.object(config.model.objects, 'count', return_value=0))
            render = stack.enter_context(patch.object(views, 'render'))
            views.em_secpes_administracao_dados_aplicacao_cursos(self.request())
        itens = render.call_args.args[2]['catalogos_administracao']
        self.assertNotIn('feriados', [item['slug'] for item in itens])
        self.assertNotIn('Geral', [item['grupo'] for item in itens])
        self.assertIn('cursos', [item['slug'] for item in itens])

    def test_anonimo_redirecionado(self):
        response = views.em_secpes_administracao_dados_aplicacao_cursos(
            self.request(user=AnonymousUser()))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)

    def test_sem_permissao_nao_acede_a_nenhuma_operacao(self):
        user = Mock(is_authenticated=True)
        user.groups.filter.return_value = []
        for view, kwargs in (
            (views.em_secpes_administracao_dados_aplicacao_cursos, {}),
            (views.em_secpes_administracao_dados_aplicacao_cursos_formulario, {}),
            (views.em_secpes_administracao_dados_aplicacao_cursos_eliminar, {'pk': 7}),
        ):
            response = view(self.request('post', user=user), **kwargs)
            self.assertEqual(response.status_code, 302)
            self.assertIn('/acesso_negado/', response.url)

    def test_formulario_exige_nome_e_valida_ambito(self):
        # Renderiza o fragmento sem os context processors globais que consultam a BD.
        def render_fragmento(template, context, request):
            return get_template(template).render({**context, 'csrf_token': 'teste'})

        with patch.object(views, 'render_to_string', side_effect=render_fragmento):
            response = views.em_secpes_administracao_dados_aplicacao_cursos_formulario(
                self.request('post', {'nome': ' ', 'ambito': 'Inválido'}))
        self.assertEqual(response.status_code, 422)
        data = json.loads(response.content)
        self.assertIn('catalogo-field-errors', data['html'])
        self.assertFalse(data['success'])

    def test_criar_e_editar_guardam_campos_do_catalogo(self):
        for pk in (None, 7):
            curso = Cursos(pk=pk, nome='Anterior') if pk else None
            with (patch.object(views, 'get_object_or_404', return_value=curso),
                  patch.object(views.transaction, 'atomic', return_value=nullcontext()),
                  patch.object(Cursos, 'save') as save):
                response = views.em_secpes_administracao_dados_aplicacao_cursos_formulario(
                    self.request('post', {
                        'nome': 'Curso de condução', 'codigo': 'C01', 'ambito': 'Militar/Civil',
                        'carta_curso_viaturas': 'true', 'ordenacao_carta_curso_viaturas': '3',
                    }), pk=pk)
            self.assertEqual(response.status_code, 200)
            self.assertTrue(json.loads(response.content)['success'])
            save.assert_called_once()
            if curso is not None:
                self.assertEqual(curso.nome, 'Curso de condução')
                self.assertTrue(curso.carta_curso_viaturas)
                self.assertEqual(curso.ordenacao_carta_curso_viaturas, 3)

    def test_listagem_paginada_com_urls_da_secpes(self):
        cursos = [Cursos(pk=i, nome=f'Curso {i}') for i in range(1, 27)]
        with patch.object(Cursos.objects, 'order_by', return_value=cursos):
            response = views.em_secpes_administracao_dados_aplicacao_cursos(
                self.request(data={'ajax': '1', 'pagina': '2'}))
        data = json.loads(response.content)
        self.assertEqual(data['total'], 26)
        self.assertEqual(len(data['itens']), 1)
        self.assertEqual(data['inicio'], 26)
        self.assertIn('/secpes/', data['itens'][0]['editar_url'])

    def test_eliminar_exige_post(self):
        response = views.em_secpes_administracao_dados_aplicacao_cursos_eliminar(
            self.request(), pk=7)
        self.assertEqual(response.status_code, 405)

    def test_eliminacao_protege_dependencias(self):
        for dependente in (True, False):
            curso = Mock(_state=SimpleNamespace(db='default'))
            collector = Mock(data={Cursos: {curso}}, field_updates={})
            collector.fast_deletes = [Mock(exists=Mock(return_value=dependente))]
            with (patch.object(views.transaction, 'atomic', return_value=nullcontext()),
                  patch.object(views, 'get_object_or_404', return_value=curso),
                  patch.object(views, 'Collector', return_value=collector),
                  patch.object(Cursos.objects, 'select_for_update')):
                response = views.em_secpes_administracao_dados_aplicacao_cursos_eliminar(
                    self.request('post'), pk=7)
            self.assertEqual(response.status_code, 409 if dependente else 200)
            self.assertEqual(curso.delete.call_count, 0 if dependente else 1)
