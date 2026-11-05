import json
from django.contrib.auth.models import Group, User
from django.test import Client, TestCase
from django.urls import reverse
from modulos.administracao.models import FormandosUEOOrigem, PostosCategoriasCivis
from modulos.pessoas.vinculadas.models import FormacaoEmCurso, FormandosFormacaoEmCurso, FormandosPerfil, OfertaFormativa


class GestaoPerfisTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_user(username='admin-perfis')
        cls.admin.groups.add(Group.objects.create(name='ADMIN Administradores'))
        cls.user = User.objects.create_user(username='01234567')
        cls.outro = User.objects.create_user(username='02345678')
        pessoa = cls.user.pessoa_vinculada
        pessoa.nome, pessoa.apelido_em_uso = 'ANA MARIA SOUSA', 'SOUSA'
        pessoa.save()
        identificacao = cls.user.pessoa_vinculada_identificacao
        identificacao.ramo = 'Marinha'
        identificacao.save()
        oferta = OfertaFormativa.objects.create(designacao='Curso de teste')
        cls.curso = FormacaoEmCurso.objects.create(oferta_formativa=oferta, codigo_curso='A')
        cls.curso_b = FormacaoEmCurso.objects.create(oferta_formativa=oferta, codigo_curso='B')
        cls.inscricao = FormandosFormacaoEmCurso.objects.create(user=cls.user, formacao_em_curso=cls.curso)
        cls.segunda = FormandosFormacaoEmCurso.objects.create(user=cls.outro, formacao_em_curso=cls.curso)
        cls.estranha = FormandosFormacaoEmCurso.objects.create(user=cls.user, formacao_em_curso=cls.curso_b)
        cls.ueo = FormandosUEOOrigem.objects.create(nome='Regimento de teste', abreviatura='RT')

    def setUp(self):
        self.client.force_login(self.admin)
        self.url = reverse('em_secform_formandos_perfis')

    def dados(self, **extra):
        return {'ueo': self.ueo.pk, 'ramo_fonte': 'Marinha', 'arma_servico': 'TM',
                'proveniencia_aumentos': 'VU', 'tipo_formacao': '', 'nr_cfs': '', **extra}

    def post(self, **extra):
        return self.client.post(self.url, json.dumps({'curso': self.curso.pk, 'inscricao': self.inscricao.pk,
                                                     'dados': self.dados(), **extra}), content_type='application/json')

    def test_listar_prefill_ramo_sem_criar_perfis(self):
        from bs4 import BeautifulSoup
        response = self.client.get(self.url, {'curso': self.curso.pk, 'formato': 'json'})
        self.assertEqual(response.status_code, 200, response.content)
        self.assertEqual(response.json()['total'], 2)
        html = BeautifulSoup(response.json()['html'], 'html.parser')
        row = html.select_one('tr[data-id="' + str(self.inscricao.pk) + '"]')
        self.assertEqual(row.select_one('[name=ramo_fonte] option[selected]')['value'], 'Marinha')
        self.assertIn('01234567 ANA SOUSA', row.get_text())
        self.assertFalse(FormandosPerfil.objects.exists())
        self.assertEqual({r['data-id'] for r in html.select('tr')}, {str(self.inscricao.pk), str(self.segunda.pk)})

    def test_atualizar_cria_um_perfil_e_preserva_campos_fora_da_tabela(self):
        self.assertEqual(self.post().status_code, 200)
        perfil = FormandosPerfil.objects.get(user=self.user)
        perfil.numero_cartao, perfil.marca = 42, 'Marca existente'
        perfil.save()
        response = self.post(dados=self.dados(tipo_formacao='CFS', nr_cfs='123'))
        self.assertEqual(response.status_code, 200, response.content)
        perfil.refresh_from_db()
        self.assertTrue(perfil.cfs)
        self.assertFalse(perfil.tpo)
        self.assertEqual(perfil.nr_cfs, '123')
        self.assertEqual(perfil.numero_cartao, 42)
        self.assertEqual(perfil.marca, 'Marca existente')
        self.assertEqual(FormandosPerfil.objects.filter(user=self.user).count(), 1)
        self.assertFalse(FormandosPerfil.objects.filter(user=self.outro).exists())

    def test_tpo_cfs_e_nenhum_sao_mutuamente_exclusivos(self):
        for tipo, expected in [('CFS', (False, True)), ('TPO', (True, False)), ('', (False, False))]:
            self.assertEqual(self.post(dados=self.dados(tipo_formacao=tipo)).status_code, 200)
            perfil = FormandosPerfil.objects.get(user=self.user)
            self.assertEqual((perfil.tpo, perfil.cfs), expected)
        response = self.post(dados=self.dados(tipo_formacao='TPO+CFS'))
        self.assertEqual(response.status_code, 400)
        self.assertIn('tipo_formacao', response.json()['errors'])

    def test_prefill_nao_sobrepoe_ramo_guardado(self):
        from modulos.gestao.services.perfis_formandos import linhas_perfis
        FormandosPerfil.objects.create(user=self.user, ueo=self.ueo, ramo_fonte='GNR')
        row = next(r for r in linhas_perfis(self.curso.pk) if r['inscricao'].pk == self.inscricao.pk)
        self.assertEqual(row['form'].initial['ramo_fonte'], 'GNR')

    def test_validacao_ueo_e_escolhas_sem_gravar(self):
        response = self.post(dados=self.dados(ueo='', arma_servico='INVÁLIDA'))
        self.assertEqual(response.status_code, 400)
        self.assertIn('ueo', response.json()['errors'])
        self.assertIn('arma_servico', response.json()['errors'])
        self.assertFalse(FormandosPerfil.objects.exists())

    def test_impede_editar_inscricao_de_outro_curso(self):
        self.assertEqual(self.post(inscricao=self.estranha.pk).status_code, 400)
        self.assertFalse(FormandosPerfil.objects.exists())

    def test_perfis_repetidos_sao_assinalados_e_nao_alterados(self):
        for _ in range(2):
            FormandosPerfil.objects.create(user=self.user, ueo=self.ueo)
        self.assertEqual(self.post().status_code, 400)
        response = self.client.get(self.url, {'curso': self.curso.pk, 'formato': 'json'})
        self.assertIn('Existem vários perfis', response.json()['html'])

    def test_listagem_segue_ordem_dos_postos(self):
        from modulos.gestao.services.perfis_formandos import linhas_perfis
        for user, ordem in [(self.user, 20), (self.outro, 10)]:
            posto = PostosCategoriasCivis.objects.create(abreviatura='Teste', ordem=ordem)
            identificacao = user.pessoa_vinculada_identificacao
            identificacao.posto_categoria_civil = posto
            identificacao.save()
        self.assertEqual([r['inscricao'].pk for r in linhas_perfis(self.curso.pk)], [self.segunda.pk, self.inscricao.pk])

    def test_permissoes_csrf_e_payload_invalido(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.admin)
        self.assertEqual(client.post(self.url, '{}', content_type='application/json').status_code, 403)
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(self.url).status_code, 302)
        self.client.force_login(self.admin)
        self.assertEqual(self.client.post(self.url, '[]', content_type='application/json').status_code, 400)

    def test_guardar_todos_e_validacao_sem_alteracoes_parciais(self):
        payload = {'curso': self.curso.pk, 'linhas': [
            {'inscricao': self.inscricao.pk, 'dados': self.dados(tipo_formacao='TPO')},
            {'inscricao': self.segunda.pk, 'dados': self.dados(ueo='')},
        ]}
        response = self.client.post(self.url, json.dumps(payload), content_type='application/json')
        self.assertEqual(response.status_code, 400)
        self.assertIn(str(self.segunda.pk), response.json()['errors'])
        self.assertFalse(FormandosPerfil.objects.exists())
        payload['linhas'][1]['dados']['ueo'] = self.ueo.pk
        response = self.client.post(self.url, json.dumps(payload), content_type='application/json')
        self.assertEqual(response.status_code, 200, response.content)
        self.assertEqual(FormandosPerfil.objects.count(), 2)
        self.assertTrue(FormandosPerfil.objects.get(user=self.user).tpo)

    def test_guardar_todos_rejeita_inscricoes_repetidas_ou_de_outro_curso(self):
        for ids in [(self.inscricao.pk, self.inscricao.pk), (self.inscricao.pk, self.estranha.pk)]:
            payload = {'curso': self.curso.pk, 'linhas': [{'inscricao': pk, 'dados': self.dados()} for pk in ids]}
            self.assertEqual(self.client.post(self.url, json.dumps(payload), content_type='application/json').status_code, 400)
            self.assertFalse(FormandosPerfil.objects.exists())
