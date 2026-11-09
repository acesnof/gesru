from django.contrib.auth.models import Group, User
from django.test import Client, TestCase
from django.urls import reverse
from modulos.administracao.models import EntidadeAssinaCertificados, FormandosUEOOrigem
from bs4 import BeautifulSoup


class AdministracaoCursoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_user(username='admin-modal')
        cls.admin.groups.add(Group.objects.create(name='ADMIN Administradores'))
        cls.secretaria = User.objects.create_user(username='secretaria-modal')
        cls.secretaria.groups.add(Group.objects.create(name='EM SecForm Secretaria'))

    def setUp(self):
        self.client.force_login(self.admin)
        self.ueos_url = reverse('em_secform_ueo_origem') + '?formato=modal'
        self.entidades_url = reverse('em_secform_entidade_assina_certificados_editar') + '?formato=modal'

    def test_ueo_criar_editar_apagar_sem_redirecionar(self):
        self.assertEqual(self.client.get(self.ueos_url).status_code, 200)
        response = self.client.post(self.ueos_url, {'nome': 'Regimento de Transmissões',
            'abreviatura': 'RTm', 'preposicao_contraida': 'do'})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['ok'])
        ueo = FormandosUEOOrigem.objects.get(abreviatura='RTm')
        edit = reverse('em_secform_ueo_origem_editar', kwargs={'pk': ueo.pk}) + '?formato=modal'
        response = self.client.get(edit)
        self.assertIn('Regimento de Transmissões', response.json()['html'])
        response = self.client.post(edit, {'nome': 'Unidade editada', 'abreviatura': 'UE', 'preposicao_contraida': 'da'})
        self.assertEqual(response.status_code, 200)
        ueo.refresh_from_db()
        self.assertEqual(ueo.nome, 'Unidade editada')
        delete = reverse('em_secform_ueo_origem_apagar', kwargs={'pk': ueo.pk}) + '?formato=modal'
        self.assertEqual(self.client.get(delete).status_code, 405)
        self.assertTrue(FormandosUEOOrigem.objects.filter(pk=ueo.pk).exists())
        self.assertEqual(self.client.post(delete).status_code, 200)
        self.assertFalse(FormandosUEOOrigem.objects.filter(pk=ueo.pk).exists())

    def test_ueo_validacao_devolve_formulario_com_erros(self):
        response = self.client.post(self.ueos_url, {'nome': '', 'abreviatura': 'UE', 'preposicao_contraida': 'do'})
        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.json()['ok'])
        self.assertIn('errorlist', response.json()['html'])
        self.assertFalse(FormandosUEOOrigem.objects.exists())

    def test_entidades_checkboxes_normais_e_gravacao(self):
        response = self.client.get(self.entidades_url)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(EntidadeAssinaCertificados.objects.exists())
        html = BeautifulSoup(response.json()['html'], 'html.parser')
        self.assertEqual(len(html.select('input[type=checkbox].cf-native-checkbox')), 3)
        self.assertFalse(html.select('.option-input'))
        response = self.client.post(self.entidades_url, {'entidade_que_assina': 'O Comandante',
            'cmdt_nome': 'NOME TESTE', 'cmdt_posto': 'Coronel', 'assina_cmdt': 'on',
            'scmdt_nome': 'SEGUNDO', 'scmdt_posto': 'Tenente-Coronel',
            'outro_nome': 'OUTRO', 'outro_posto': 'Major'})
        self.assertEqual(response.status_code, 200)
        entidade = EntidadeAssinaCertificados.objects.get(pk=1)
        self.assertTrue(entidade.assina_cmdt)
        self.assertFalse(entidade.assina_2cmdt)
        self.assertFalse(entidade.assina_outro)
        self.assertEqual(entidade.outro_nome, 'OUTRO')

    def test_permissoes_e_csrf_preservados(self):
        self.client.force_login(self.secretaria)
        self.assertEqual(self.client.get(self.ueos_url).status_code, 302)
        self.assertEqual(self.client.post(self.entidades_url, {}).status_code, 302)
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.admin)
        self.assertEqual(client.post(self.ueos_url, {'nome': 'Sem token'}).status_code, 403)
