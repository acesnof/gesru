from datetime import date
from io import BytesIO
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from django.contrib.auth.models import AnonymousUser, Group, User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.http import Http404
from django.test import RequestFactory, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from docx import Document
from PIL import Image

from modulos.administracao.ficha_individual import SECOES, contexto_ficha, documento_word
from modulos.administracao.views.views_ficha_individual import admin_pessoa_ficha_individual
from modulos.pessoas.vinculadas import models as pessoas
from modulos.administracao.models import Concelhos, Freguesias, UnidadesEstabelecimentosOrgaos


class FichaIndividualTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner, cls.exportador, cls.outro = User.objects.bulk_create([
            User(username='12345678'), User(username='exportador', first_name='Ana', last_name='Teste'), User(username='outro'),
        ])
        cls.exportador.groups.add(Group.objects.create(name='ADMIN Adicionar Utilizadores'))
        cls.pessoa = pessoas.PessoaVinculada.objects.create(pk=90101, user=cls.owner, nome='Pessoa <de> Teste')
        cls.admin = pessoas.PessoaVinculada.objects.create(pk=90102, user=cls.outro, nome='Outra Pessoa', conta_administrativa=True)
        pessoas.PessoaVinculadaIdentificacao.objects.create(user=cls.owner, codigo_antiguidade_relativa='123.456', em_formacao=True, observacoes='Observação de identificação')
        pessoas.PessoaVinculadaFiliacao.objects.create(user=cls.owner, nome_pai='Pai de Teste', nome_mae='Mãe de Teste', data_nascimento_pai=date(1960, 1, 2))
        pessoas.PessoaVinculadaNaturalidade.objects.create(user=cls.owner, data_nascimento=date(1990, 5, 6))
        pessoas.PessoaVinculadaResidencia.objects.create(user=cls.owner, morada='Rua de Teste 10', codigo_postal='4000123')
        pessoas.PessoaVinculadaContactos.objects.create(user=cls.owner, email='teste@example.test', emergencia_nome_contatar='Contacto de Teste', emergencia_numero_telefone='123456789')
        pessoas.PessoaVinculadaOutrosDados.objects.create(user=cls.owner, numero_identificacao_fiscal='999999990')
        pessoas.PessoaVinculadaFormacaoAcademica.objects.create(user=cls.owner, habilitacoes_literarias='LICENCIATURA', area='Informática')
        pessoas.PessoaVinculadaColocacaoGeral.objects.create(user=cls.owner, data_colocacao_subunidade=date(2026, 1, 2))
        pessoas.PessoaVinculadaDescendentes.objects.create(user=cls.owner, nome='Descendente Um', data_nascimento=date(2010, 1, 1))
        pessoas.PessoaVinculadaDescendentes.objects.create(user=cls.owner, nome='Descendente Dois', data_nascimento=date(2012, 1, 1))
        pessoas.PessoaVinculadaCarreiraGeral.objects.create(user=cls.owner, data_incorporacao=date(2009, 2, 3), turno='Turno de Teste')
        pessoas.PessoaVinculadaCarreiraCursos.objects.create(user=cls.owner, data_inicio=date(2020, 1, 1), observacoes='Curso de Teste Um')
        pessoas.PessoaVinculadaCarreiraCursos.objects.create(user=cls.owner, data_inicio=date(2021, 1, 1), observacoes='Curso de Teste Dois')
        pessoas.PessoaVinculadaCarreiraCertificacoes.objects.create(user=cls.owner, data=date(2022, 1, 1), observacoes='Certificação de Teste')
        pessoas.PessoaVinculadaCarreiraCursos.objects.create(user=cls.outro, observacoes='Curso de Outra Pessoa')

    def setUp(self):
        self.factory = RequestFactory()

    def request(self, data=None, pk=None, user=None):
        request = self.factory.get(reverse('admin_pessoa_ficha_individual', args=[pk or self.pessoa.pk]), data or {})
        request.user = user or self.exportador
        return admin_pessoa_ficha_individual(request, pk or self.pessoa.pk)

    def test_preview_completo_e_com_rodape_do_exportador(self):
        response = self.request()
        self.assertEqual(response.status_code, 200)
        html = response.content.decode()
        for valor in ['Pessoa &lt;de&gt; Teste', 'Pai de Teste', 'Mãe de Teste', '4000-123', 'teste@example.test',
                      '999999990', 'LICENCIATURA', 'Descendente Um', 'Descendente Dois', 'Curso de Teste Um',
                      'Curso de Teste Dois', 'Certificação de Teste', 'Turno de Teste', 'Observação de identificação',
                      'Ana Teste', 'exportador', 'Exportar Word', 'window.print()', 'data-ficha-data']:
            self.assertIn(valor, html)
        self.assertNotIn('Curso de Outra Pessoa', html)
        self.assertNotIn('Justiça', html)
        self.assertIn(timezone.localtime().strftime('%d/%m/%Y'), html)
        self.assertEqual(response['Cache-Control'], 'private, no-store')

    def test_word_contem_os_mesmos_dados_e_rodape_paginado(self):
        response = self.request({'formato': 'word'})
        self.assertEqual(response.status_code, 200)
        self.assertIn('.docx', response['Content-Disposition'])
        doc = Document(BytesIO(response.content))
        texto = '\n'.join(p.text for p in doc.paragraphs)
        texto += '\n'.join(cell.text for tabela in doc.tables for row in tabela.rows for cell in row.cells)
        for valor in ['Pessoa <de> Teste', 'Pai de Teste', 'Descendente Um', 'Descendente Dois', 'Curso de Teste Um',
                      'Curso de Teste Dois', 'Certificação de Teste', '999999990']:
            self.assertIn(valor, texto)
        self.assertNotIn('123,456', texto)
        self.assertNotIn('Em formação', texto)
        self.assertNotIn('Curso de Outra Pessoa', texto)
        footer = '\n'.join(p.text for p in doc.sections[0].footer.paragraphs)
        self.assertIn('Ana Teste', footer)
        self.assertIn('exportador', footer)
        self.assertIn(timezone.localtime().strftime('%d/%m/%Y'), footer)
        self.assertAlmostEqual(doc.sections[0].page_width.mm, 210, places=1)
        self.assertAlmostEqual(doc.sections[0].page_height.mm, 297, places=1)
        with ZipFile(BytesIO(response.content)) as archive:
            xml = archive.read('word/footer1.xml').decode()
            self.assertIn('PAGE', xml)
            self.assertIn('NUMPAGES', xml)

    def test_cobertura_limitada_aos_tres_separadores_sem_justica(self):
        classes = {model.__name__ for _, blocos in SECOES for _, model in blocos}
        self.assertIn('PessoaVinculadaImpedimentoFuncaoCargo', classes)
        self.assertIn('PessoaVinculadaCarreiraQualificacao', classes)
        self.assertFalse(any('JD' in nome or 'Justica' in nome for nome in classes))

    def test_moradas_compostas_e_contactos_de_emergencia_separados(self):
        concelho = Concelhos.objects.create(nome_concelho='Porto')
        localidade = Freguesias.objects.create(nome_freguesia='Porto', concelho=concelho)
        freguesia = Freguesias.objects.create(nome_freguesia='Ramalde', concelho=concelho)
        pessoas.PessoaVinculadaResidencia.objects.filter(user=self.owner).update(
            morada='Rua do Monte Alegre nº400 R/C B', codigo_postal='4250299', concelho=concelho, freguesia=freguesia,
        )
        pessoas.PessoaVinculadaContactos.objects.filter(user=self.owner).update(
            emergencia_morada='Rua de Emergência 20', emergencia_codigo_postal='4000123', emergencia_localidade=localidade,
        )
        contexto = contexto_ficha(self.pessoa, self.exportador)
        residencia = contexto['secoes'][0]['blocos'][6]['registos'][0]
        campos = [campo for linha in residencia['linhas'] for campo in linha]
        valores = {campo['label']: campo['valor'] for campo in campos}
        self.assertEqual(valores['Concelho'], 'Porto')
        self.assertEqual(valores['Freguesia'], 'Ramalde')
        self.assertEqual(valores['Morada'], 'Rua do Monte Alegre nº400 R/C B, 4250-299 Ramalde')
        contactos = contexto['secoes'][0]['blocos'][7]['registos']
        self.assertEqual([registo['titulo'] for registo in contactos], ['Contactos pessoais', 'Contacto em caso de emergência'])
        campos_emergencia = [campo for linha in contactos[1]['linhas'] for campo in linha]
        self.assertIn('Rua de Emergência 20, 4000-123 Porto', [campo['valor'] for campo in campos_emergencia])
        html = self.request().content.decode()
        self.assertIn('Rua do Monte Alegre nº400 R/C B, 4250-299 Ramalde', html)
        self.assertIn('Contacto em caso de emergência', html)
        self.assertNotIn('Código postal de emergência', html)
        doc = Document(BytesIO(documento_word(contexto)))
        texto = '\n'.join(p.text for p in doc.paragraphs) + '\n'.join(c.text for t in doc.tables for r in t.rows for c in r.cells)
        self.assertIn('Contacto em caso de emergência', texto)
        self.assertIn('Rua de Emergência 20, 4000-123 Porto', texto)

    def test_campos_omitidos_e_label_ueo(self):
        unidade = UnidadesEstabelecimentosOrgaos.objects.create(extenso='Unidade de Teste')
        pessoas.PessoaVinculadaColocacaoGeral.objects.filter(user=self.owner).update(
            unidade_estabelecimento_orgao=unidade, cenge=True, compge_cmd_seccmd=True,
            compge_pel1=True, compge_pel2=True, compge_pel3=True,
        )
        contexto = contexto_ficha(self.pessoa, self.exportador)
        labels = [c['label'] for s in contexto['secoes'] for b in s['blocos'] for r in b['registos'] for linha in r['linhas'] for c in linha]
        self.assertIn('U/E/O', labels)
        for label in ['Código de Antiguidade Relativa', 'Em formação', 'CenGE', 'Comando/Secção de Comando',
                      'Pelotão Apoio', 'Pelotão GE (Médio)', 'Pelotão GE (Ligeiro)']:
            self.assertNotIn(label, labels)

    def test_fotografia_incluida_no_word_e_na_preview(self):
        with TemporaryDirectory(prefix='gesru-ficha-test-') as media:
            with override_settings(MEDIA_ROOT=media):
                output = BytesIO()
                Image.new('RGB', (120, 160), '#487a9a').save(output, format='PNG')
                pessoas.PessoaVinculadaFoto.objects.create(user=self.owner, foto=SimpleUploadedFile('foto.png', output.getvalue(), content_type='image/png'))
                response = self.request({'formato': 'word'})
                with ZipFile(BytesIO(response.content)) as archive:
                    self.assertTrue(any(name.startswith('word/media/') for name in archive.namelist()))
                doc = Document(BytesIO(response.content))
                cabecalho, identidade = doc.tables[:2]
                self.assertIn('FICHA INDIVIDUAL', cabecalho.cell(0, 1).text)
                self.assertNotIn('12345678', cabecalho.cell(0, 1).text)
                self.assertIn('Pessoa <de> Teste', identidade.cell(0, 0).text)
                self.assertAlmostEqual(identidade.cell(0, 0).width.mm, 150, places=1)
                self.assertAlmostEqual(identidade.cell(0, 1).width.mm, 30, places=1)
                self.assertTrue(identidade.cell(0, 1)._tc.xpath('.//w:drawing'))
                foto_word = doc.inline_shapes[-1]
                self.assertLessEqual(foto_word.width.mm, 24.01)
                self.assertLessEqual(foto_word.height.mm, 31.01)
                self.assertIn('img_fotos_pessoas/', self.request().content.decode())

    def test_falta_de_dados_nao_impede_a_exportacao(self):
        pessoas.PessoaVinculadaIdentificacao.objects.filter(user=self.owner).delete()
        pessoas.PessoaVinculadaColocacaoGeral.objects.filter(user=self.owner).delete()
        self.assertEqual(self.request({'formato': 'word'}).status_code, 200)
        self.assertEqual(self.request().status_code, 200)

    def test_permissoes_e_recusa_de_contas_administrativas(self):
        self.assertEqual(self.request(user=AnonymousUser()).status_code, 302)
        self.assertEqual(self.request(user=self.owner).status_code, 302)
        with self.assertRaises(Http404):
            self.request(pk=self.admin.pk)
