from importlib import import_module
from pathlib import Path
import re

from auditlog.context import disable_auditlog
from django.contrib.auth.models import AnonymousUser, Group, User
from django.test import RequestFactory, TestCase
from django.urls import resolve, reverse

from modulos.gestao.detalhe_pessoa import contexto_detalhe_pessoa
from modulos.pessoas.vinculadas import models as pessoas


class DetalhePessoaTests(TestCase):
    perfis = (
        ('em_secpes', 'EM SecPes Pessoal'), ('ccs', 'CCS Secretaria'),
        ('compge', 'CompGE Secretaria'), ('btm', 'BTm Secretaria'),
        ('btm_ccs', 'BTm CCS Secretaria'), ('btm_ctm', 'BTm CTm Secretaria'),
        ('btm_ctmap', 'BTm CTmAp Secretaria'),
    )

    @classmethod
    def setUpTestData(cls):
        # Os menus partilhados pressupõem a existência dos grupos configurados.
        nomes = set()
        for raiz in (Path('templates'), Path('modulos/gestao/templates')):
            for path in raiz.rglob('*.html'):
                nomes.update(re.findall(r"has_group:\s*['\"]([^'\"]+)['\"]", path.read_text(encoding='utf-8')))
        Group.objects.bulk_create([Group(name=nome) for nome in nomes])

    def setUp(self):
        audit = disable_auditlog()
        audit.__enter__()
        self.addCleanup(audit.__exit__, None, None, None)
        self.owner, self.operador, self.outro = User.objects.bulk_create([
            User(username='12345678'), User(username='operador'), User(username='outro'),
        ])
        self.pessoa = pessoas.PessoaVinculada.objects.create(user=self.owner, nome='Militar <Teste>')
        pessoas.PessoaVinculadaIdentificacao.objects.create(
            user=self.owner, codigo_antiguidade_relativa='123.456', em_formacao=True,
        )
        pessoas.PessoaVinculadaContactos.objects.create(user=self.owner, email='militar@example.test')
        pessoas.PessoaVinculadaCarreiraCursos.objects.create(user=self.owner, observacoes='Curso Um')
        pessoas.PessoaVinculadaCarreiraCursos.objects.create(user=self.owner, observacoes='Curso Dois')
        pessoas.PessoaVinculadaCarreiraCursos.objects.create(user=self.outro, observacoes='Curso Alheio')
        self.factory = RequestFactory()

    def chamar(self, perfil, acao, utilizador=None, data=None):
        nome = f'{perfil}_{acao}'
        url = reverse(nome, kwargs={'pk': self.pessoa.pk})
        request = self.factory.get(url, data or {})
        request.user = utilizador if utilizador is not None else self.operador
        return resolve(url).func(request, pk=self.pessoa.pk)

    def autorizar(self, grupo):
        self.operador.groups.clear()
        self.operador.groups.add(Group.objects.get_or_create(name=grupo)[0])

    def test_contexto_omite_blocos_vazios_e_inclui_campos_internos(self):
        contexto = contexto_detalhe_pessoa(self.pessoa, self.operador, 'em_secpes_pessoa_ficha_individual')
        blocos = [b for s in contexto['detalhe_secoes'] for b in s['blocos']]
        self.assertTrue(all(b['registos'] for b in blocos))
        self.assertNotIn('Descendentes', [b['titulo'] for b in blocos])
        campos = [c for b in blocos for r in b['registos'] for linha in r['linhas'] for c in linha]
        self.assertNotIn('123,456', [c['valor'] for c in campos])
        self.assertNotIn('Em formação', [c['label'] for c in campos])
        self.assertNotIn('Curso Alheio', [c['valor'] for c in campos])
        self.assertNotIn('Função em QOP', [b['titulo'] for b in blocos])

    def test_funcoes_qop_diretas_e_acumulacoes_organicas_nos_sete_perfis(self):
        from datetime import date
        from modulos.qop.models import QOP, QOPCargoPostoPessoal, QOPReferenciaOrgao

        qop = QOP.objects.create(referencia='QOP-TESTE', nome='Quadro de Teste')
        superior = QOPReferenciaOrgao.objects.create(
            qop=qop, referencia='04', subunidade_orgao='CENTRO DE GUERRA ELETRÓNICA',
        )
        referencia = QOPReferenciaOrgao.objects.create(
            qop=qop, referencia='04.01', subunidade_orgao='COMANDO', referencia_superior=superior,
        )
        primaria = QOPCargoPostoPessoal.objects.create(
            qop=qop, referencia=referencia, numero_ordem=0, cargo='Cargo Principal',
            pessoa_vinculada=self.pessoa, tipo_funcao_organica='Primária',
            data_inicio_funcoes=date(2026, 11, 1), os_data_inicio_funcoes='123/26',
        )
        QOPCargoPostoPessoal.objects.create(
            qop=qop, numero_ordem=2, cargo='Cargo Direto Acumulado',
            pessoa_vinculada=self.pessoa, tipo_funcao_organica='Em Acumulação',
        )
        organica = QOPCargoPostoPessoal.objects.create(qop=qop, numero_ordem=3, cargo='Cargo Acumulado Orgânico')
        organica.acumulacao.add(primaria)
        manual = QOPCargoPostoPessoal.objects.create(
            qop=qop, numero_ordem=4, cargo='Cargo de Outra Pessoa',
            pessoa_vinculada_id=None, tipo_funcao_organica='Primária',
        )
        manual.acumulacao.add(primaria)
        inativo = QOP.objects.create(referencia='ANTIGO', ativo=False)
        QOPCargoPostoPessoal.objects.create(qop=inativo, pessoa_vinculada=self.pessoa, cargo='Cargo de QOP Antigo')
        contexto = contexto_detalhe_pessoa(self.pessoa, self.operador, 'em_secpes_pessoa_ficha_individual')
        colocacao = next(s for s in contexto['detalhe_secoes'] if s['titulo'] == 'Colocação')
        bloco = next(b for b in colocacao['blocos'] if b['titulo'] == 'Função em QOP')
        self.assertEqual(len(bloco['registos']), 3)
        campos = [c['valor'] for r in bloco['registos'] for linha in r['linhas'] for c in linha]
        hierarquia = '[04] CENTRO DE GUERRA ELETRÓNICA\n[04.01] COMANDO'
        for valor in ('0', '01/11/2026 (O.S. 123/26)', hierarquia):
            self.assertIn(valor, campos)
        labels = {c['label'] for r in bloco['registos'] for linha in r['linhas'] for c in linha}
        self.assertEqual(labels, {
            'QOP', 'Subunidade/Órgão', 'Nº de Ordem', 'Cargo/Função',
            'Data de início de funções',
        })
        for perfil, grupo in self.perfis:
            with self.subTest(perfil=perfil):
                self.autorizar(grupo)
                html = self.chamar(perfil, 'pessoas_vinculadas_detalhe').content.decode()
                for valor in ('Função em QOP', 'Cargo Principal', 'Cargo Direto Acumulado', 'Cargo Acumulado Orgânico'):
                    self.assertIn(valor, html)
                self.assertNotIn('Cargo de Outra Pessoa', html)
                self.assertNotIn('Cargo de QOP Antigo', html)
                self.assertIn(hierarquia.replace('\n', '<br>'), html)
                ficha = self.chamar(perfil, 'pessoa_ficha_individual').content.decode()
                self.assertIn(hierarquia.replace('\n', '<br>'), ficha)
                self.assertIn('Cargo Acumulado Orgânico', ficha)
                self.assertIn('qop-table', ficha)
                self.verificar_word_qop(self.chamar(perfil, 'pessoa_ficha_individual', data={'formato': 'word'}), hierarquia)

        from modulos.administracao.views.views_ficha_individual import admin_pessoa_ficha_individual
        from modulos.gestao.v_views.views_em_secpes_ficha import em_secpes_pessoal_ficha_individual

        for view, grupo in (
            (admin_pessoa_ficha_individual, 'ADMIN Adicionar Utilizadores'),
            (em_secpes_pessoal_ficha_individual, 'EM SecPes Pessoal Sargento de Pessoal'),
        ):
            with self.subTest(view=view.__name__):
                self.autorizar(grupo)
                request = self.factory.get('/')
                request.user = self.operador
                html = view(request, pk=self.pessoa.pk).content.decode()
                self.assertIn(hierarquia.replace('\n', '<br>'), html)
                self.assertIn('Cargo Acumulado Orgânico', html)
                request = self.factory.get('/', {'formato': 'word'})
                request.user = self.operador
                self.verificar_word_qop(view(request, pk=self.pessoa.pk), hierarquia)

    def verificar_word_qop(self, response, hierarquia):
        from io import BytesIO
        from docx import Document

        self.assertEqual(response.status_code, 200)
        doc = Document(BytesIO(response.content))
        tabelas = [t for t in doc.tables if t.cell(0, 0).text == 'QOP']
        self.assertEqual(len(tabelas), 1)
        tabela = tabelas[0]
        self.assertEqual(len(tabela.rows), 4)
        self.assertEqual(len(tabela.columns), 5)
        texto = ' '.join(c.text for row in tabela.rows for c in row.cells)
        for valor in (hierarquia, 'Cargo Principal', 'Cargo Direto Acumulado', 'Cargo Acumulado Orgânico', '01/11/2026 (O.S. 123/26)'):
            self.assertIn(valor, texto)

    def test_detalhes_dos_sete_perfis(self):
        for perfil, grupo in self.perfis:
            with self.subTest(perfil=perfil):
                self.autorizar(grupo)
                response = self.chamar(perfil, 'pessoas_vinculadas_detalhe')
                self.assertEqual(response.status_code, 200)
                html = response.content.decode()
                for valor in ('militar@example.test', 'Curso Um', 'Curso Dois', 'target="_blank"'):
                    self.assertIn(valor, html)
                self.assertNotIn('Curso Alheio', html)
                self.assertIn(reverse(f'{perfil}_pessoa_ficha_individual', args=[self.pessoa.pk]), html)

    def test_campos_da_colocacao_dependem_da_subunidade(self):
        from modulos.administracao.models import Subunidades

        colocacao = pessoas.PessoaVinculadaColocacaoGeral.objects.create(user=self.owner)
        campos_omitidos = ('cenge', 'compge_cmd_seccmd', 'compge_pel1', 'compge_pel2', 'compge_pel3')
        for abreviatura in ('CompGE', 'CCS', 'BTm/CCS', 'BTm/CTm', 'BTm/CTmAp', None):
            with self.subTest(subunidade=abreviatura):
                subunidade = Subunidades.objects.create(abreviatura=abreviatura) if abreviatura else None
                pessoas.PessoaVinculadaColocacaoGeral.objects.filter(pk=colocacao.pk).update(subunidade=subunidade)
                contexto = contexto_detalhe_pessoa(self.pessoa, self.operador, 'em_secpes_pessoa_ficha_individual')
                labels = {
                    campo['label'] for secao in contexto['detalhe_secoes']
                    for bloco in secao['blocos'] for registo in bloco['registos']
                    for linha in registo['linhas'] for campo in linha
                }
                for nome in campos_omitidos:
                    label = str(colocacao._meta.get_field(nome).verbose_name)
                    self.assertNotIn(label, labels)
                self.assertEqual('Não Orgânico' in labels, abreviatura in ('CCS', 'BTm/CCS'))

    def test_fichas_e_word_dos_sete_perfis(self):
        for perfil, grupo in self.perfis:
            with self.subTest(perfil=perfil):
                self.autorizar(grupo)
                response = self.chamar(perfil, 'pessoa_ficha_individual')
                self.assertEqual(response.status_code, 200)
                self.assertIn('Militar &lt;Teste&gt;', response.content.decode())
                self.assertEqual(response['Cache-Control'], 'private, no-store')
                word = self.chamar(perfil, 'pessoa_ficha_individual', data={'formato': 'word'})
                self.assertEqual(word.status_code, 200)
                self.assertIn('wordprocessingml.document', word['Content-Type'])

    def test_fichas_exigem_permissoes_do_respetivo_perfil(self):
        for perfil, grupo in self.perfis:
            with self.subTest(perfil=perfil):
                self.assertEqual(self.chamar(perfil, 'pessoa_ficha_individual', AnonymousUser()).status_code, 302)
                self.assertEqual(self.chamar(perfil, 'pessoa_ficha_individual', self.outro).status_code, 302)
                self.autorizar(grupo)
                module = import_module(f'modulos.gestao.v_views.views_{perfil}')
                request = self.factory.post('/')
                request.user = self.operador
                response = getattr(module, f'{perfil}_pessoa_ficha_individual')(request, pk=self.pessoa.pk)
                self.assertEqual(response.status_code, 405)
