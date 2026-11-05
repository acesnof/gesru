import json
from datetime import datetime
from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth.models import Group, User
from django.http import HttpResponse
from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone

from modulos.pessoas.vinculadas.models import FormacaoEmCurso, FormandosFormacaoEmCurso, OfertaFormativa
from modulos.gestao.services.curso_formacao import CAMPOS_CURSO, CAMPOS_GUIA


class GestaoCursoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_user(username='admin-curso')
        cls.admin.groups.add(Group.objects.create(name='ADMIN Administradores'))
        cls.user = User.objects.create_user(username='01234567')
        pessoa = cls.user.pessoa_vinculada
        pessoa.nome, pessoa.apelido_em_uso = 'ANA MARIA SOUSA', 'SOUSA'
        pessoa.save()
        cls.outro = User.objects.create_user(username='02345678')
        oferta = OfertaFormativa.objects.create(designacao='Curso de teste')
        cls.curso = FormacaoEmCurso.objects.create(codigo_curso='CURSO A', oferta_formativa=oferta)
        cls.curso_b = FormacaoEmCurso.objects.create(codigo_curso='CURSO B', oferta_formativa=oferta)
        cls.inscricao = FormandosFormacaoEmCurso.objects.create(user=cls.user, formacao_em_curso=cls.curso,
            nr_guia_marcha='GM 12', data_apresentacao=timezone.make_aware(datetime(2026, 11, 5, 9, 30)),
            classificacao_ib=Decimal('15.00'), secr_cmd_fecho=True)
        cls.segunda = FormandosFormacaoEmCurso.objects.create(user=cls.outro, formacao_em_curso=cls.curso)
        cls.estranha = FormandosFormacaoEmCurso.objects.create(user=cls.user, formacao_em_curso=cls.curso_b)

    def setUp(self):
        self.client.force_login(self.admin)
        self.url = reverse('em_secform_formandos_curso_formacao')

    def dados(self, inscricao=None, **extra):
        inscricao = inscricao or self.inscricao
        data = {name: '' for name in CAMPOS_CURSO + CAMPOS_GUIA}
        data.update(id=inscricao.pk, aproveitamento='Com Aproveitamento', classificacao='17.25',
                    diploma_certificado='Frequência', nr_guia_marcha='GM 12',
                    data_apresentacao='2026-11-05T09:30', data_fecho='2026-11-05T17:30')
        return {**data, **extra}

    def post(self, linhas):
        return self.client.post(self.url, json.dumps({'curso': self.curso.pk, 'linhas': linhas}), content_type='application/json')

    def test_lista_apenas_inscricoes_do_curso_e_identificacao(self):
        from bs4 import BeautifulSoup
        response = self.client.get(self.url, {'curso': self.curso.pk, 'formato': 'json'})
        self.assertEqual(response.status_code, 200, response.content)
        data = response.json()
        self.assertEqual(data['total'], 2)
        html = BeautifulSoup(data['html'], 'html.parser')
        self.assertEqual({r['data-id'] for r in html.select('tr')}, {str(self.inscricao.pk), str(self.segunda.pk)})
        self.assertIn('01234567 ANA SOUSA', html.get_text())
        self.assertEqual(html.select_one('[name=data_apresentacao]')['value'], '2026-11-05T09:30')

    def test_guardar_individual_preserva_pessoa_curso_e_outros_campos(self):
        response = self.post([self.dados()])
        self.assertEqual(response.status_code, 200, response.content)
        self.inscricao.refresh_from_db()
        self.assertEqual(self.inscricao.classificacao, Decimal('17.25'))
        self.assertEqual(self.inscricao.formacao_em_curso_id, self.curso.pk)
        self.assertEqual(self.inscricao.user_id, self.user.pk)
        self.assertEqual(self.inscricao.classificacao_ib, Decimal('15.00'))
        self.assertTrue(self.inscricao.secr_cmd_fecho)
        self.assertEqual(timezone.localtime(self.inscricao.data_fecho).hour, 17)
        self.segunda.refresh_from_db()
        self.assertIsNone(self.segunda.classificacao)

    def test_lote_valida_tudo_sem_gravar_parcialmente(self):
        response = self.post([self.dados(), self.dados(self.segunda, classificacao='abc')])
        self.assertEqual(response.status_code, 400)
        self.assertIn('classificacao', response.json()['errors'][str(self.segunda.pk)])
        self.inscricao.refresh_from_db()
        self.assertIsNone(self.inscricao.classificacao)
        response = self.post([self.dados(), self.dados(self.segunda, classificacao='12.00')])
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()['ids']), 2)

    def test_rejeita_inscricao_de_outro_curso_e_ids_repetidos(self):
        self.assertEqual(self.post([self.dados(self.estranha)]).status_code, 400)
        self.assertEqual(self.post([self.dados(), self.dados()]).status_code, 400)

    def test_datas_guia_e_escolhas_sao_validadas(self):
        response = self.post([self.dados(data_fecho='2026-11-04T10:00', aproveitamento='Inválido')])
        self.assertEqual(response.status_code, 400)
        fields = response.json()['errors'][str(self.inscricao.pk)]
        self.assertIn('data_fecho', fields)
        self.assertIn('aproveitamento', fields)

    def test_campos_opcionais_podem_ser_limpos(self):
        data = {name: '' for name in CAMPOS_CURSO + CAMPOS_GUIA}
        self.assertEqual(self.post([{**data, 'id': self.inscricao.pk}]).status_code, 200)
        self.inscricao.refresh_from_db()
        self.assertIsNone(self.inscricao.data_apresentacao)
        self.assertIsNone(self.inscricao.classificacao)

    def test_permissoes_csrf_e_pedido_invalido(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.admin)
        self.assertEqual(client.post(self.url, '{}', content_type='application/json').status_code, 403)
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(self.url).status_code, 302)
        self.client.force_login(self.admin)
        self.assertEqual(self.client.post(self.url, '[]', content_type='application/json').status_code, 400)

    def test_contexto_inclui_cursos_sem_carregar_inscricoes(self):
        with patch('modulos.gestao.v_views.views_em_secform_formandos.render', return_value=HttpResponse()) as render:
            self.assertEqual(self.client.get(self.url).status_code, 200)
        self.assertEqual(len(render.call_args.args[2]['cursos']), 2)
