import json
from unittest.mock import patch

from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse
from modulos.administracao.models import OrganizacaoGruposSeguranca

from modulos.pessoas.vinculadas.models import PessoaVinculada


class ContaModalTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_user(username='admin123')
        cls.admin.groups.add(Group.objects.get_or_create(name='ADMIN Administradores')[0])
        cls.editor = User.objects.create_user(username='editor12')
        cls.editor.groups.add(Group.objects.get_or_create(name='ADMIN Adicionar Utilizadores')[0])
        cls.target = User.objects.create_user(username='12345678', password='Before!932')
        cls.grupo = Group.objects.create(name='Grupo de teste')
        cls.target.groups.add(cls.grupo)
        cls.secao = OrganizacaoGruposSeguranca.objects.create(grupo_geral='Permissões organizadas', ordem=1)
        cls.secao.grupos_seguranca.set(Group.objects.all())
        cls.pessoa = PessoaVinculada.objects.get(user=cls.target)

    def setUp(self):
        self.client.force_login(self.admin)

    def url(self, tipo='permissoes', pessoa=None):
        return reverse('admin_pessoa_conta_modal', args=[(pessoa or self.pessoa).pk, tipo])

    def test_locked_nim_ignores_submitted_value_and_saves_groups(self):
        html = self.client.get(self.url()).json()['html']
        self.assertIn('data-pv-nim-lock', html)
        self.assertIn('aria-pressed="false"', html)
        for data in ({'pv-conta-username': 'Silva'}, {}):
            response = self.client.post(self.url(), data)
            self.assertTrue(response.json()['sucesso'])
            self.target.refresh_from_db()
            self.assertEqual(self.target.username, '12345678')
            self.assertFalse(self.target.groups.exists())

    def test_modal_and_all_groups(self):
        response = self.client.get(self.url())
        self.assertEqual(response.status_code, 200)
        html = response.json()['html']
        self.assertIn('Selecionar todos', html)
        self.assertIn('Grupo de teste', html)
        self.assertNotIn(self.target.password, html)
        groups = list(Group.objects.values_list('pk', flat=True))
        response = self.client.post(self.url(), {'pv-conta-desbloquear_nim': '1', 'pv-conta-username': '87654321', 'pv-conta-role': groups})
        self.assertTrue(response.json()['sucesso'])
        self.target.refresh_from_db()
        self.assertEqual(self.target.username, '87654321')
        self.assertEqual(set(self.target.groups.values_list('pk', flat=True)), set(groups))
        self.assertTrue(self.target.check_password('Before!932'))
        self.client.post(self.url(), {'pv-conta-desbloquear_nim': '1', 'pv-conta-username': '87654321'})
        self.assertFalse(self.target.groups.exists())

    def test_unorganized_groups_are_hidden_and_preserved_when_saving(self):
        oculto = Group.objects.create(name='Permissão fora das secções')
        self.target.groups.add(oculto)
        html = self.client.get(self.url()).json()['html']
        self.assertNotIn('Outros grupos', html)
        self.assertNotIn(oculto.name, html)
        self.assertIn(self.grupo.name, html)
        response = self.client.post(self.url(), {'pv-conta-desbloquear_nim': '1', 'pv-conta-username': '87654321'})
        self.assertTrue(response.json()['sucesso'])
        self.assertEqual(set(self.target.groups.values_list('pk', flat=True)), {oculto.pk})
        response = self.client.post(self.url(), {'pv-conta-desbloquear_nim': '1', 'pv-conta-username': '87654321', 'pv-conta-role': oculto.pk})
        self.assertEqual(response.status_code, 422)
        self.assertTrue(Group.objects.filter(pk=oculto.pk).exists())

    def test_global_list_uses_ajax_screen(self):
        from modulos.autenticacao.templatetags.admin_tags import register
        url = reverse('admin_pessoas_vinculadas_lista_global')
        # The shared navigation expects the production catalogue of groups.
        with patch.dict(register.filters, {'has_group': lambda user, name: user.groups.filter(name=name).exists()}):
            response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'administracao/pessoas_vinculadas/lista_global.html')
        self.assertContains(response, 'data-pv-servidor="1"')
        ajax = self.client.get(url, {'q': self.target.username}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(ajax.json()['total_filtrado'], 1)

    def test_editor_cannot_change_groups(self):
        self.client.force_login(self.editor)
        response = self.client.post(self.url(), {'pv-conta-desbloquear_nim': '1', 'pv-conta-username': '87654321', 'pv-conta-role': self.admin.groups.first().pk})
        self.assertTrue(response.json()['sucesso'])
        self.assertEqual(list(self.target.groups.values_list('pk', flat=True)), [self.grupo.pk])

    def test_normal_list_renders_shared_table_and_modals_without_bulk_controls(self):
        from modulos.autenticacao.templatetags.admin_tags import register
        from modulos.administracao.models import SituacoesAtuais
        from modulos.pessoas.vinculadas.models import PessoaVinculadaIdentificacao
        ativo = SituacoesAtuais.objects.create(situacao_atual='Ativo')
        PessoaVinculadaIdentificacao.objects.filter(user=self.target).update(situacao_atual=ativo)
        with patch.dict(register.filters, {'has_group': lambda user, name: user.groups.filter(name=name).exists()}):
            response = self.client.get(reverse('admin_pessoas_vinculadas_lista'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'administracao/pessoas_vinculadas/lista.html')
        self.assertTemplateUsed(response, 'administracao/pessoas_vinculadas/_lista_pessoas_tabela.html')
        for conteudo in ('pvPesquisaRapida', 'pvModalEdicao', 'lista-pessoas.js', 'Permissões', 'Password', 'Apagar', '> Ficha</a>'):
            self.assertContains(response, conteudo)
        for conteudo in ('id="pvSelecionarTodas"', 'id="pvAlterarSubunidade"', 'id="pvPaginaAnterior"', 'id="pvFiltrosSituacao"', 'pv-selecionar-pessoa', 'js/lista-global.js', 'id="pvOrdenarAntiguidadeAsc"', 'id="pvOrdenarAntiguidadeDesc"'):
            self.assertNotContains(response, conteudo)

    def test_invalid_nim_and_group_leave_account_unchanged(self):
        for data in [
            {'pv-conta-desbloquear_nim': '1', 'pv-conta-username': self.admin.username},
            {'pv-conta-desbloquear_nim': '1', 'pv-conta-username': '87654321', 'pv-conta-role': '9999999'},
        ]:
            response = self.client.post(self.url(), data)
            self.assertEqual(response.status_code, 422)
            self.target.refresh_from_db()
            self.assertEqual(self.target.username, '12345678')
            self.assertEqual(list(self.target.groups.values_list('pk', flat=True)), [self.grupo.pk])

    def test_password_is_hashed_and_validation_does_not_echo_it(self):
        response = self.client.post(self.url('password'), {'pv-conta-password': 'New!secure927', 'pv-conta-confirmar_password': 'New!secure927'})
        self.assertTrue(response.json()['sucesso'])
        self.target.refresh_from_db()
        self.assertTrue(self.target.check_password('New!secure927'))
        response = self.client.post(self.url('password'), {'pv-conta-password': 'x' * 21})
        self.assertEqual(response.status_code, 422)
        self.assertNotIn('x' * 21, response.json()['html'])
        self.target.refresh_from_db()
        self.assertTrue(self.target.check_password('New!secure927'))

    def test_own_password_keeps_session(self):
        pessoa = PessoaVinculada.objects.get(user=self.admin)
        response = self.client.post(self.url('password', pessoa), {'pv-conta-password': 'New!secure927', 'pv-conta-confirmar_password': 'New!secure927'})
        self.assertTrue(response.json()['sucesso'])
        self.assertEqual(self.client.get(self.url()).status_code, 200)

    def test_access_and_administrative_account(self):
        PessoaVinculada.objects.filter(pk=self.pessoa.pk).update(conta_administrativa=True)
        self.assertEqual(self.client.get(self.url()).status_code, 200)
        self.client.force_login(self.editor)
        self.assertEqual(self.client.get(self.url()).status_code, 404)
        self.client.force_login(self.target)
        self.assertEqual(self.client.get(self.url()).status_code, 302)
        self.client.logout()
        self.assertEqual(self.client.get(self.url()).status_code, 302)

    def test_password_confirmation_required_and_must_match(self):
        for confirmacao in ('', 'Different!927'):
            response = self.client.post(self.url('password'), {
                'pv-conta-password': 'New!secure927', 'pv-conta-confirmar_password': confirmacao,
            })
            self.assertEqual(response.status_code, 422)
            if confirmacao:
                self.assertIn('As passwords não coincidem.', response.json()['html'])
            self.target.refresh_from_db()
            self.assertTrue(self.target.check_password('Before!932'))

    def test_delete_requires_all_three_confirmations_and_get_is_read_only(self):
        response = self.client.get(self.url('apagar'))
        self.assertEqual(response.status_code, 200)
        self.assertIn('data-pv-apagar-submit hidden disabled', response.json()['html'])
        campos = ['confirmar_conta', 'confirmar_dados', 'confirmar_definitivo']
        for mask in range(7):
            data = {'pv-conta-' + campo: 'on' for i, campo in enumerate(campos) if mask & (1 << i)}
            self.assertEqual(self.client.post(self.url('apagar'), data).status_code, 422)
            self.assertTrue(User.objects.filter(pk=self.target.pk).exists())
        response = self.client.post(self.url('apagar'), {'pv-conta-' + campo: 'on' for campo in campos})
        self.assertTrue(response.json()['sucesso'])
        self.assertEqual(response.json()['apagada_id'], self.pessoa.pk)
        self.assertFalse(User.objects.filter(pk=self.target.pk).exists())
        self.assertFalse(PessoaVinculada.objects.filter(pk=self.pessoa.pk).exists())

    def test_delete_rejects_administrative_accounts(self):
        PessoaVinculada.objects.filter(pk=self.pessoa.pk).update(conta_administrativa=True)
        self.client.force_login(self.editor)
        self.assertEqual(self.client.post(self.url('apagar'), {
            'pv-conta-confirmar_conta': 'on', 'pv-conta-confirmar_dados': 'on',
            'pv-conta-confirmar_definitivo': 'on',
        }).status_code, 404)
        self.assertTrue(User.objects.filter(pk=self.target.pk).exists())

    def test_administrative_list_and_all_actions_for_administrator(self):
        from modulos.autenticacao.templatetags.admin_tags import register
        PessoaVinculada.objects.filter(pk=self.pessoa.pk).update(conta_administrativa=True, nome='Conta Teste')
        url = reverse('admin_pessoas_vinculadas_lista_ca')
        with patch.dict(register.filters, {'has_group': lambda user, name: user.groups.filter(name=name).exists()}):
            response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Contas Administrativas')
        self.assertContains(response, 'pvModalEdicao')
        self.assertNotContains(response, 'id="pvSelecionarTodas"')
        self.assertNotContains(response, 'id="pvPaginaAnterior"')
        response = self.client.get(url, {'q': 'Conta Teste'}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(response.json()['total_filtrado'], 1)
        for tipo in ('identificacao', 'colocacao'):
            self.assertEqual(self.client.get(reverse('admin_pessoas_vinculadas_editar_modal', args=[self.pessoa.pk, tipo])).status_code, 200)
        for tipo in ('permissoes', 'password', 'apagar'):
            self.assertEqual(self.client.get(self.url(tipo)).status_code, 200)
        self.assertEqual(self.client.get(reverse('admin_pessoa_ficha_individual', args=[self.pessoa.pk])).status_code, 200)
        self.assertTrue(self.client.post(self.url(), {'pv-conta-desbloquear_nim': '1', 'pv-conta-username': '87654321'}).json()['sucesso'])
        self.assertTrue(self.client.post(self.url('password'), {'pv-conta-password': 'New!secure927', 'pv-conta-confirmar_password': 'New!secure927'}).json()['sucesso'])
        self.client.force_login(self.editor)
        self.assertEqual(self.client.get(url).status_code, 302)
        self.assertEqual(self.client.get(reverse('admin_pessoas_vinculadas_editar_modal', args=[self.pessoa.pk, 'identificacao'])).status_code, 404)
