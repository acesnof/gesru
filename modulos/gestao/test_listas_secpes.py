from unittest.mock import patch
import re

from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from modulos.administracao.models import FormasPrestacaoServico, SituacoesAtuais, SituacoesGerais, PostosCategoriasCivis
from modulos.pessoas.vinculadas.models import PessoaVinculada, PessoaVinculadaIdentificacao


class ListasSecpesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.operator = User.objects.create_user(username='operador')
        cls.operator.groups.add(Group.objects.get_or_create(name='ADMIN Administradores')[0])
        PessoaVinculada.objects.filter(user=cls.operator).update(conta_administrativa=True)
        cls.operator.pessoa_vinculada.refresh_from_db()
        cls.users = User.objects.bulk_create([User(username=f'ls{i:06d}') for i in range(503)])
        cls.pessoas = PessoaVinculada.objects.bulk_create([
            PessoaVinculada(user=user, nome='João Alvo' if i == 501 else f'Pessoa {i:03d}', conta_administrativa=i == 502)
            for i, user in enumerate(cls.users)
        ])
        cls.rc = FormasPrestacaoServico.objects.create(abreviatura='RC', extenso='Contrato')
        cls.rce = FormasPrestacaoServico.objects.create(abreviatura='RCE', extenso='Contrato Especial')
        cls.ativo = SituacoesAtuais.objects.create(situacao_atual='Ativo')
        PessoaVinculadaIdentificacao.objects.bulk_create([
            PessoaVinculadaIdentificacao(user=user, situacao_atual=cls.ativo,
                                        forma_prestacao_servico=cls.rce if i == 501 else cls.rc)
            for i, user in enumerate(cls.users)
        ])

    def setUp(self):
        self.client.force_login(self.operator)

    def test_quick_search_finds_rce_in_both_lists_and_excludes_administrative_accounts(self):
        for name in ('em_secpes_pessoal_administracao_utilizadores_lista', 'em_secpes_pessoal_administracao_utilizadores_lista_global'):
            with self.subTest(name=name):
                response = self.client.get(reverse(name), {'q': 'RCE'}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json()['total'], 1)
                self.assertIn('pv-badge-warning2">RCE</span>', response.json()['html'])
                self.assertIn('secpes-selecionar', response.json()['html'])
                self.assertIn('class="pv-individual-action" href="/gestao/', response.json()['html'])
                self.assertIn(reverse('em_secpes_pessoal_ficha_individual', args=[self.pessoas[501].pk]), response.json()['html'])
                self.assertIn('secpes-ficha', response.json()['html'])
                self.assertNotIn('onclick="window.open', response.json()['html'])
                response = self.client.get(reverse(name), {'q': self.users[502].username}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
                self.assertEqual(response.json()['total'], 0)

    def test_global_search_uses_entire_queryset_not_only_current_page(self):
        url = reverse('em_secpes_pessoal_administracao_utilizadores_lista_global')
        response = self.client.get(url, HTTP_X_REQUESTED_WITH='XMLHttpRequest').json()
        self.assertEqual(response['total'], 502)
        self.assertEqual(response['html'].count('data-pessoa-id='), 500)
        self.assertIn('page=2', response['paginacao'])
        response = self.client.get(url, {'q': 'JOAO alvo'}, HTTP_X_REQUESTED_WITH='XMLHttpRequest').json()
        self.assertEqual(response['total'], 1)
        self.assertIn('João Alvo', response['html'])

    def test_templates_share_selection_and_keep_bulk_operations(self):
        from modulos.autenticacao.templatetags.admin_tags import register
        for name in ('em_secpes_pessoal_administracao_utilizadores_lista', 'em_secpes_pessoal_administracao_utilizadores_lista_global'):
            with patch.dict(register.filters, {'has_group': lambda user, name: user.groups.filter(name=name).exists()}):
                response = self.client.get(reverse(name), {'q': 'RCE'})
            self.assertEqual(response.status_code, 200)
            for text in ('secpesSelecionarTodas', 'secpesPesquisa', 'Editar Situação Atual', 'Editar Colocação', 'Apagar Selecionados', 'pv-table table-hover'):
                self.assertContains(response, text)
            self.assertNotContains(response, 'id="tabela_global_admin"')

    def test_existing_bulk_modals_and_active_deletion_guard(self):
        for nome in ('em_secpes_pessoal_administracao_utilizadores_editar_situacao_atual_modal',
                     'em_secpes_pessoal_administracao_utilizadores_editar_colocacao_modal'):
            response = self.client.post(reverse(nome), {'ids': [self.pessoas[501].pk]})
            self.assertEqual(response.status_code, 200)
            self.assertTrue(response.json()['success'])
            self.assertIn('João Alvo', response.json()['html'])
        response = self.client.post(reverse('em_secpes_pessoal_administracao_utilizadores_apagar_em_massa'), {'ids': [self.pessoas[501].pk]})
        self.assertFalse(response.json()['success'])
        self.assertTrue(User.objects.filter(pk=self.users[501].pk).exists())

    def test_ordering_matches_normal_and_global_administration_lists(self):
        adido = SituacoesAtuais.objects.create(situacao_atual='Adido')
        colaborador = SituacoesAtuais.objects.create(situacao_atual='Colaborador')
        geral = SituacoesGerais.objects.create(situacao_geral='Militar')
        p1 = PostosCategoriasCivis.objects.create(situacao_geral=geral, abreviatura='P1', ordem=1)
        p2 = PostosCategoriasCivis.objects.create(situacao_geral=geral, abreviatura='P2', ordem=2)
        for i, (situacao, codigo, posto) in enumerate([
            (self.ativo, 10, p1), (self.ativo, 2, p2),
            (adido, 1, p2), (adido, 999, p1), (colaborador, 1, p2), (colaborador, 999, p1),
        ]):
            PessoaVinculada.objects.filter(pk=self.pessoas[i].pk).update(nome=f'Ordemsec {i}')
            PessoaVinculadaIdentificacao.objects.filter(user=self.users[i]).update(
                situacao_atual=situacao, codigo_antiguidade_relativa=codigo, posto_categoria_civil=posto,
            )
        for nome, indices in [
            ('em_secpes_pessoal_administracao_utilizadores_lista', [1, 0, 3, 2, 5, 4]),
            ('em_secpes_pessoal_administracao_utilizadores_lista_global', [0, 3, 5, 1, 2, 4]),
        ]:
            html = self.client.get(reverse(nome), {'q': 'Ordemsec'}, HTTP_X_REQUESTED_WITH='XMLHttpRequest').json()['html']
            ids = [int(value) for value in re.findall(r'data-pessoa-id="(\d+)"', html)]
            self.assertEqual(ids, [self.pessoas[i].pk for i in indices])

    def test_ficha_and_word_use_secpes_permissions(self):
        self.operator.groups.set([Group.objects.get_or_create(name='EM SecPes Pessoal Sargento de Pessoal')[0]])
        url = reverse('em_secpes_pessoal_ficha_individual', args=[self.pessoas[501].pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'João Alvo')
        self.assertContains(response, 'href="?formato=word"')
        response = self.client.get(url, {'formato': 'word'})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.content.startswith(b'PK'))
        self.assertIn('application/vnd.openxmlformats', response['Content-Type'])
        self.assertEqual(self.client.get(reverse('em_secpes_pessoal_ficha_individual', args=[self.pessoas[502].pk])).status_code, 404)
        self.operator.groups.clear()
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.logout()
        self.assertEqual(self.client.get(url).status_code, 302)
