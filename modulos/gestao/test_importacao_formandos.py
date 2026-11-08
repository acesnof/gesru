import io
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import patch

from django.contrib.auth.models import Group, User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from openpyxl import Workbook

from modulos.gestao.services import importacao_formandos as service


class LeituraFormandosTests(SimpleTestCase):
    def test_pdf_sem_dependencia_devolve_mensagem_em_vez_de_erro_500(self):
        import builtins
        importar = builtins.__import__
        def sem_pypdf(name, *args, **kwargs):
            if name == 'pypdf':
                raise ModuleNotFoundError("No module named 'pypdf'")
            return importar(name, *args, **kwargs)
        with patch('builtins.__import__', side_effect=sem_pypdf):
            with self.assertRaisesMessage(service.ValidationError, 'instalar a dependência pypdf'):
                service.ler_fonte(SimpleUploadedFile('nota.pdf', b'%PDF-1.4'))

    def setUp(self):
        self.postos = [SimpleNamespace(pk=1, abreviatura='Sold', extenso='Soldado', situacao_geral_id=1)]
        self.formas = [SimpleNamespace(pk=2, abreviatura='RC', extenso='Regime de Contrato')]

    def parse(self, texto):
        return service.extrair_candidatos(service.ler_fonte(texto=texto), self.postos, self.formas)

    def test_nota_pontuacao_nomes_e_zeros(self):
        rows, _ = self.parse('a. SOLD RC NIM 00142525; JOÃO PEDRO FREITAS FERNANDES, da ES;\nb. SOLD RC NIM 14957424, GONÇALO M. SILVANO ALVES LAPA, do RTm;')
        self.assertEqual(rows[0]['nim'], '00142525')
        self.assertEqual(rows[0]['nome'], 'JOÃO PEDRO FREITAS FERNANDES')
        self.assertEqual(rows[1]['apelido_em_uso'], 'LAPA')
        self.assertEqual(rows[0]['posto_categoria_civil'], 1)

    def test_duplicados_e_abreviatura_desconhecida(self):
        rows, warnings = self.parse('XYZ RC NIM 01234567, ANA SOUSA\nSOLD RC NIM 01234567, ANA SOUSA')
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['posto_categoria_civil'], '')
        self.assertEqual(len(warnings), 1)

    def test_csv_com_cabecalho_e_zeros(self):
        rows, _ = self.parse('NIM,Nome,Posto,Regime\n01234567,ANA SOUSA,SOLD,RC')
        self.assertEqual(rows[0]['nome'], 'ANA SOUSA')
        self.assertEqual(rows[0]['nim'], '01234567')

    def test_importacao_mantem_deteccao_de_nim_com_oito_digitos(self):
        for nim in ('12345', '141174-J', '123456789012'):
            for texto in (f'SOLD RC NIM {nim}, ANA SOUSA',
                          f'NIM,Nome,Posto,Regime\n{nim},ANA SOUSA,SOLD,RC'):
                with self.subTest(nim=nim, texto=texto):
                    with self.assertRaisesMessage(service.ValidationError, 'NIM de 8 dígitos'):
                        self.parse(texto)
        rows, _ = self.parse('Nota 2026, referência 141174-J\nSOLD RC NIM 01508298, ANA SOUSA')
        self.assertEqual([row['nim'] for row in rows], ['01508298'])

    def test_excel_respeita_mascara_nim(self):
        wb = Workbook()
        ws = wb.active
        ws.append(['NIM', 'Nome', 'Posto', 'Regime'])
        ws.append([1234567, 'ANA SOUSA', 'SOLD', 'RC'])
        ws['A2'].number_format = '00000000'
        output = io.BytesIO()
        wb.save(output)
        rows, _ = service.extrair_candidatos(service.ler_fonte(
            SimpleUploadedFile('lista.xlsx', output.getvalue())), self.postos, self.formas)
        self.assertEqual(rows[0]['nim'], '01234567')


class GravarFormandosTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.geral = service.SituacoesGerais.objects.create(situacao_geral='Militar')
        cls.atual = service.SituacoesAtuais.objects.create(situacao_atual='Adido')
        cls.genero = service.Generos.objects.create(extenso='Feminino')
        cls.posto = service.PostosCategoriasCivis.objects.create(abreviatura='Sold', extenso='Soldado', situacao_geral=cls.geral)
        cls.forma = service.FormasPrestacaoServico.objects.create(abreviatura='RC')
        cls.forma.postos_categorias_civis.add(cls.posto)
        cls.categoria = service.CategoriasMilitares.objects.create(extenso='Praças')
        cls.categoria.postos_categorias_civis.add(cls.posto)
        cls.subcategoria = service.SubCategoriasMilitares.objects.create(extenso='Soldados')
        cls.subcategoria.postos_categorias_civis.add(cls.posto)
        cls.unidade = service.UnidadesEstabelecimentosOrgaos.objects.create(extenso='Regimento de Transmissões')
        cls.admin = User.objects.create_user(username='admin-importacao')
        cls.admin.groups.add(Group.objects.create(name='ADMIN Administradores'))
        from modulos.pessoas.vinculadas.models import OfertaFormativa
        cls.oferta = OfertaFormativa.objects.create(designacao='Curso de teste')

    def dados(self, nim='01234567'):
        return dict(nim=nim, nome='ANA MARIA SOUSA', apelido_em_uso='SOUSA', genero=self.genero.pk,
                    ramo='Exército',
                    situacao_geral=self.geral.pk, situacao_atual=self.atual.pk,
                    posto_categoria_civil=self.posto.pk, forma_prestacao_servico=self.forma.pk,
                    unidade_estabelecimento_orgao=self.unidade.pk, data_colocacao_subunidade='2026-11-09')

    def form(self):
        form = service.FormandoImportacaoForm(self.dados())
        self.assertTrue(form.is_valid(), form.errors)
        return form

    def test_ramo_default_validacao_e_rotulos_dos_postos(self):
        self.posto.equiv_marinha_abreviatura = '2MAR'
        self.posto.save()
        form = service.FormandoImportacaoForm()
        self.assertEqual(form['ramo'].value(), 'Exército')
        for ramo, label in (('Exército', 'Sold'), ('Marinha', '2MAR'), ('Força Aérea', 'Sold')):
            with self.subTest(ramo=ramo):
                form = service.FormandoImportacaoForm({**self.dados(), 'ramo': ramo})
                self.assertTrue(form.is_valid(), form.errors)
                self.assertEqual(form.fields['posto_categoria_civil'].label_from_instance(self.posto), label)
        for ramo in ('', 'Outro'):
            form = service.FormandoImportacaoForm({**self.dados(), 'ramo': ramo})
            self.assertFalse(form.is_valid())
            self.assertIn('ramo', form.errors)

    def test_grava_e_atualiza_ramo_preservando_posto_e_categorias(self):
        self.posto.equiv_marinha_abreviatura = '2MAR'
        self.posto.save()
        form = service.FormandoImportacaoForm({**self.dados(), 'ramo': 'Marinha'})
        self.assertTrue(form.is_valid(), form.errors)
        user = service.guardar_formando(form)
        self.assertEqual(user.pessoa_vinculada_identificacao.ramo, 'Marinha')
        self.assertEqual(service.dados_existentes(user)['ramo'], 'Marinha')
        form = service.FormandoImportacaoForm(self.dados(), existente=True)
        self.assertTrue(form.is_valid(), form.errors)
        user = service.guardar_formando(form, user.pk)
        ident = user.pessoa_vinculada_identificacao
        self.assertEqual(ident.ramo, 'Exército')
        self.assertEqual(ident.posto_categoria_civil_id, self.posto.pk)
        self.assertEqual(ident.categoria_militar_id, self.categoria.pk)
        self.assertEqual(ident.subcategoria_militar_id, self.subcategoria.pk)

    def test_marinha_rejeita_posto_sem_equivalencia(self):
        for abreviatura in (None, '', '   '):
            self.posto.equiv_marinha_abreviatura = abreviatura
            self.posto.save()
            form = service.FormandoImportacaoForm({**self.dados(), 'ramo': 'Marinha'})
            self.assertFalse(form.is_valid())
            self.assertIn('posto_categoria_civil', form.errors)
            self.assertEqual(form.fields['posto_categoria_civil'].label_from_instance(self.posto), '')
        form = service.FormandoImportacaoForm(self.dados())
        self.assertTrue(form.is_valid(), form.errors)

    def test_marinha_permite_qp_sem_associacao_ao_posto(self):
        self.posto.equiv_marinha_abreviatura = '2MAR'
        self.posto.save()
        qp = service.FormasPrestacaoServico.objects.create(abreviatura='QP')
        data = {**self.dados(), 'ramo': 'Marinha', 'forma_prestacao_servico': qp.pk}
        form = service.FormandoImportacaoForm(data)
        self.assertTrue(form.is_valid(), form.errors)
        user = service.guardar_formando(form)
        self.assertEqual(user.pessoa_vinculada_identificacao.forma_prestacao_servico_id, qp.pk)
        self.assertEqual(user.pessoa_vinculada_identificacao.posto_categoria_civil_id, self.posto.pk)
        self.client.force_login(self.admin)
        url = reverse('em_secform_formandos_adicionar')
        response = self.client.post(url, {**data, 'acao': 'guardar', 'user_id': user.pk})
        self.assertEqual(response.status_code, 200, response.content)
        for ramo in ('Exército', 'Força Aérea'):
            form = service.FormandoImportacaoForm({**data, 'ramo': ramo}, existente=True)
            self.assertFalse(form.is_valid())
            self.assertIn('forma_prestacao_servico', form.errors)

    def test_marinha_continua_a_exigir_regime_existente(self):
        self.posto.equiv_marinha_abreviatura = '2MAR'
        self.posto.save()
        for regime in ('', '999999'):
            form = service.FormandoImportacaoForm({**self.dados(), 'ramo': 'Marinha', 'forma_prestacao_servico': regime})
            self.assertFalse(form.is_valid())
            self.assertIn('forma_prestacao_servico', form.errors)

    def test_lista_mista_preserva_ramos_e_rotulos_sem_contaminar_cache(self):
        from bs4 import BeautifulSoup
        self.posto.equiv_marinha_abreviatura = '2MAR'
        self.posto.save()
        form = service.FormandoImportacaoForm({**self.dados(), 'ramo': 'Marinha'})
        self.assertTrue(form.is_valid(), form.errors)
        user = service.guardar_formando(form)
        self.client.force_login(self.admin)
        url = reverse('em_secform_formandos_adicionar')
        response = self.client.post(url, {'acao': 'analisar', 'texto':
            'SOLD RC NIM 01234567, ANA SOUSA\nSOLD RC NIM 02345678, NOVO FORMANDO'})
        self.assertEqual(response.status_code, 200)
        rows = BeautifulSoup(response.json()['registos'], 'html.parser').select('tr')
        self.assertEqual(rows[0].select_one('[name="ramo"] option[selected]')['value'], 'Marinha')
        self.assertEqual(rows[0].select_one('[name="posto_categoria_civil"] option[selected]').text, '2MAR')
        self.assertEqual(rows[1].select_one('[name="ramo"] option[selected]')['value'], 'Exército')
        self.assertEqual(rows[1].select_one('[name="posto_categoria_civil"] option[selected]').text, 'Sold')
        ativo = service.SituacoesAtuais.objects.create(situacao_atual='Ativo')
        service.PessoaVinculadaIdentificacao.objects.filter(user=user).update(situacao_atual=ativo)
        response = self.client.post(url, {'acao': 'analisar', 'texto': 'SOLD RC NIM 01234567, ANA SOUSA'})
        row = BeautifulSoup(response.json()['registos'], 'html.parser').select_one('tr')
        self.assertTrue(row.select_one('[name="ramo"]').has_attr('disabled'))
        self.assertEqual(row.select_one('[name="posto_categoria_civil"] option[selected]').text, '2MAR')

    def test_grava_tres_modelos_e_defaults(self):
        user = service.guardar_formando(self.form())
        self.assertEqual(user.pessoa_vinculada_identificacao.codigo_antiguidade_relativa, Decimal('999.000'))
        self.assertFalse(user.has_usable_password())
        self.assertTrue(user.pessoa_vinculada.acesso_a_aplicacao)
        self.assertFalse(user.pessoa_vinculada.conta_administrativa)
        self.assertEqual(user.pessoa_vinculada_identificacao.categoria_militar_id, self.categoria.pk)
        self.assertEqual(user.pessoa_vinculada_identificacao.subcategoria_militar_id, self.subcategoria.pk)
        colocacao = user.pessoa_vinculada_colocacao
        self.assertEqual(colocacao.data_colocacao_subunidade, colocacao.data_colocacao_unidade_estabelecimento_orgao)

    def test_atualizacao_fixa_antiguidade_no_servidor(self):
        user = service.guardar_formando(self.form())
        service.PessoaVinculadaIdentificacao.objects.filter(user=user).update(codigo_antiguidade_relativa=Decimal('12.345'))
        self.client.force_login(self.admin)
        response = self.client.post(reverse('em_secform_formandos_adicionar'), {
            **self.dados(), 'acao': 'guardar', 'user_id': user.pk, 'codigo_antiguidade_relativa': '1.000',
        })
        self.assertEqual(response.status_code, 200, response.content)
        user.refresh_from_db()
        self.assertEqual(user.pessoa_vinculada_identificacao.codigo_antiguidade_relativa, Decimal('999.000'))
        self.assertNotIn('codigo_antiguidade_relativa', response.json()['html'])

    def test_ativo_preserva_antiguidade_ao_tentar_atualizar(self):
        user = service.guardar_formando(self.form())
        ativo = service.SituacoesAtuais.objects.create(situacao_atual='Ativo')
        service.PessoaVinculadaIdentificacao.objects.filter(user=user).update(
            situacao_atual=ativo, codigo_antiguidade_relativa=Decimal('12.345'))
        self.client.force_login(self.admin)
        response = self.client.post(reverse('em_secform_formandos_adicionar'), {
            **self.dados(), 'acao': 'guardar', 'user_id': user.pk,
        })
        self.assertEqual(response.status_code, 403)
        user.refresh_from_db()
        self.assertEqual(user.pessoa_vinculada_identificacao.codigo_antiguidade_relativa, Decimal('12.345'))

    def test_nome_e_apelido_gravados_em_maiusculas(self):
        form = service.FormandoImportacaoForm({**self.dados(), 'nome': 'Ana Maria Sousa', 'apelido_em_uso': 'Sousa'})
        self.assertTrue(form.is_valid(), form.errors)
        user = service.guardar_formando(form)
        self.assertEqual(user.pessoa_vinculada.nome, 'ANA MARIA SOUSA')
        self.assertEqual(user.pessoa_vinculada.apelido_em_uso, 'SOUSA')

    def test_verificar_nim_carrega_existente_sem_criar_utilizadores(self):
        user = service.guardar_formando(self.form())
        self.client.force_login(self.admin)
        total = User.objects.count()
        url = reverse('em_secform_formandos_adicionar')
        response = self.client.post(url, {'acao': 'verificar_nim', 'nim': user.username})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['existente'])
        self.assertEqual(response.json()['id'], user.pk)
        self.assertIn(user.pessoa_vinculada.nome, response.json()['html'])
        self.assertEqual(User.objects.count(), total)

    def test_verificar_nim_novo_devolve_campos_em_branco(self):
        self.client.force_login(self.admin)
        total = User.objects.count()
        response = self.client.post(reverse('em_secform_formandos_adicionar'), {
            'acao': 'verificar_nim', 'nim': '98765432',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()['existente'])
        from bs4 import BeautifulSoup
        html = BeautifulSoup(response.json()['html'], 'html.parser')
        self.assertEqual(html.select_one('[name=nim]')['value'], '98765432')
        for name in ('nome', 'apelido_em_uso', 'genero', 'ramo', 'situacao_geral',
                     'posto_categoria_civil', 'forma_prestacao_servico', 'data_colocacao_subunidade'):
            campo = html.select_one(f'[name={name}]')
            if campo.name == 'select':
                self.assertFalse(campo.select('option[selected]:not([value=""])'), name)
            else:
                self.assertFalse(campo.get('value'), name)
        self.assertEqual(User.objects.count(), total)

    def test_verificar_e_guardar_nim_livre(self):
        self.client.force_login(self.admin)
        url = reverse('em_secform_formandos_adicionar')
        for nim in ('12345', '141174-J', '01508298', 'ABC-12/34', 'ID COM ESPACOS'):
            with self.subTest(nim=nim):
                response = self.client.post(url, {'acao': 'verificar_nim', 'nim': nim})
                self.assertEqual(response.status_code, 200)
                self.assertFalse(response.json()['existente'])
                response = self.client.post(url, {**self.dados(nim=nim), 'acao': 'guardar'})
                self.assertEqual(response.status_code, 200, response.content)
                response = self.client.post(url, {'acao': 'verificar_nim', 'nim': nim})
                self.assertTrue(response.json()['existente'])
                self.assertTrue(User.objects.filter(username=nim).exists())

    def test_verificar_nim_rejeita_nim_invalido(self):
        self.client.force_login(self.admin)
        response = self.client.post(reverse('em_secform_formandos_adicionar'), {
            'acao': 'verificar_nim', 'nim': '   ',
        })
        self.assertEqual(response.status_code, 400)

    def test_associacao_curso_edicao_remocao_e_reentrada(self):
        from modulos.pessoas.vinculadas.models import PFA, PFACursos, FormacaoEmCurso, FormandosFormacaoEmCurso
        user = service.guardar_formando(self.form())
        outro_form = service.FormandoImportacaoForm(self.dados(nim='02345678'))
        self.assertTrue(outro_form.is_valid())
        outro = service.guardar_formando(outro_form)
        pfa = PFA.objects.create(ano=2026, ativo=True)
        plano = PFACursos.objects.create(pfa=pfa, oferta_formativa=self.oferta, data_inicio='2026-11-09')
        curso = FormacaoEmCurso.objects.create(pfa=plano, codigo_curso='TESTE')
        segundo = FormacaoEmCurso.objects.create(pfa=plano, codigo_curso='TESTE2')
        self.client.force_login(self.admin)
        url = reverse('em_secform_formandos_adicionar')
        def post(acao, ids, formacao=curso, **extra):
            return self.client.post(url, {'acao': acao, 'user_ids': ids, 'formacao_em_curso': formacao.pk,
                'diploma_certificado': 'Frequência', **extra})
        self.assertEqual(post('curso_guardar', [user.pk, outro.pk]).status_code, 200)
        previa = post('curso_prever', [user.pk, outro.pk], diploma_certificado='')
        self.assertEqual(previa.status_code, 200)
        self.assertEqual(set(previa.json()['duplicados']), {user.pk, outro.pk})
        self.assertTrue(all(p['inscrito'] for p in previa.json()['participantes']))
        self.assertTrue(all(p['nome'] for p in previa.json()['participantes']))
        duplicado = post('curso_guardar', [user.pk, outro.pk])
        self.assertEqual(duplicado.status_code, 200)
        self.assertTrue(duplicado.json()['confirmacao_necessaria'])
        self.assertIn(user.username, duplicado.json()['message'])
        self.assertEqual(post('curso_guardar', [user.pk, outro.pk],
                              duplicados_confirmados=duplicado.json()['duplicados']).status_code, 200)
        self.assertEqual(post('curso_guardar', [user.pk, outro.pk], curso_anterior=curso.pk).status_code, 200)
        self.assertEqual(FormandosFormacaoEmCurso.objects.count(), 2)
        self.assertEqual(post('curso_retirar', [outro.pk]).status_code, 200)
        self.assertFalse(FormandosFormacaoEmCurso.objects.filter(user=outro).exists())
        previa = post('curso_prever', [user.pk, outro.pk], diploma_certificado='')
        estados = {p['id']: p['inscrito'] for p in previa.json()['participantes']}
        self.assertEqual(estados, {user.pk: True, outro.pk: False})
        previa_excluida = post('curso_prever', [user.pk, outro.pk], excluded_ids=[outro.pk])
        self.assertEqual([p['id'] for p in previa_excluida.json()['participantes']], [user.pk])
        self.assertEqual(post('curso_guardar', [user.pk, outro.pk], segundo, curso_anterior=curso.pk, excluded_ids=[outro.pk],
            diploma_certificado='Com Aproveitamento').status_code, 200)
        self.assertFalse(FormandosFormacaoEmCurso.objects.filter(user=outro).exists())
        inscricao = FormandosFormacaoEmCurso.objects.get(user=user)
        self.assertEqual(inscricao.formacao_em_curso_id, segundo.pk)
        self.assertEqual(inscricao.diploma_certificado, 'Com Aproveitamento')
        aviso = post('curso_guardar', [user.pk, outro.pk], segundo)
        self.assertTrue(aviso.json()['confirmacao_necessaria'])
        self.assertIn(user.username, aviso.json()['message'])
        self.assertFalse(FormandosFormacaoEmCurso.objects.filter(user=outro).exists())
        self.assertEqual(post('curso_guardar', [user.pk, outro.pk], segundo,
                              duplicados_confirmados=aviso.json()['duplicados']).status_code, 200)
        inscricao.refresh_from_db()
        self.assertEqual(inscricao.diploma_certificado, 'Com Aproveitamento')
        self.assertEqual(FormandosFormacaoEmCurso.objects.filter(user=outro, formacao_em_curso=segundo).count(), 1)
        self.assertEqual(post('curso_apagar', [user.pk, outro.pk], segundo).status_code, 200)
        self.assertFalse(FormandosFormacaoEmCurso.objects.exists())

    def test_carregar_curso_devolve_apenas_inscritos_sem_alterar_situacoes(self):
        from modulos.pessoas.vinculadas.models import PFA, PFACursos, FormacaoEmCurso, FormandosFormacaoEmCurso
        user = service.guardar_formando(self.form())
        outra = service.SituacoesAtuais.objects.create(situacao_atual='Outra')
        service.PessoaVinculadaIdentificacao.objects.filter(user=user).update(situacao_atual=outra)
        pfa = PFA.objects.create(ano=2026, ativo=True)
        plano = PFACursos.objects.create(pfa=pfa, oferta_formativa=self.oferta)
        curso = FormacaoEmCurso.objects.create(pfa=plano, codigo_curso='CONSULTA')
        vazio = FormacaoEmCurso.objects.create(pfa=plano, codigo_curso='VAZIO')
        FormandosFormacaoEmCurso.objects.create(user=user, formacao_em_curso=curso, diploma_certificado='Frequência')
        self.client.force_login(self.admin)
        url = reverse('em_secform_formandos_adicionar')
        response = self.client.post(url, {'acao': 'curso_carregar', 'formacao_em_curso': curso.pk})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['total'], 1)
        self.assertEqual(response.json()['curso']['id'], curso.pk)
        self.assertIn('CONSULTA', response.json()['curso']['titulo'])
        self.assertIn(user.username, response.json()['registos'])
        user.refresh_from_db()
        self.assertEqual(user.pessoa_vinculada_identificacao.situacao_atual_id, outra.pk)
        response = self.client.post(url, {'acao': 'curso_carregar', 'formacao_em_curso': vazio.pk})
        self.assertEqual(response.json()['total'], 0)
        self.assertEqual(response.json()['registos'], '')

    def test_guardar_forca_adido_mesmo_com_situacao_enviada_diferente(self):
        user = service.guardar_formando(self.form())
        outra = service.SituacoesAtuais.objects.create(situacao_atual='Outra')
        service.PessoaVinculadaIdentificacao.objects.filter(user=user).update(situacao_atual=outra)
        self.client.force_login(self.admin)
        response = self.client.post(reverse('em_secform_formandos_adicionar'), {
            **self.dados(), 'acao': 'guardar', 'user_id': user.pk, 'situacao_atual': outra.pk,
        })
        self.assertEqual(response.status_code, 200)
        user.refresh_from_db()
        self.assertEqual(user.pessoa_vinculada_identificacao.situacao_atual_id, self.atual.pk)

    def test_associar_curso_converte_nao_ativos_em_adidos_e_preserva_ativos(self):
        from modulos.pessoas.vinculadas.models import PFA, PFACursos, FormacaoEmCurso
        user = service.guardar_formando(self.form())
        form = service.FormandoImportacaoForm(self.dados(nim='02345678'))
        self.assertTrue(form.is_valid(), form.errors)
        ativo = service.guardar_formando(form)
        outra = service.SituacoesAtuais.objects.create(situacao_atual='Outra')
        situacao_ativo = service.SituacoesAtuais.objects.create(situacao_atual='Ativo')
        service.PessoaVinculadaIdentificacao.objects.filter(user=user).update(situacao_atual=outra)
        service.PessoaVinculadaIdentificacao.objects.filter(user=ativo).update(situacao_atual=situacao_ativo)
        curso = FormacaoEmCurso.objects.create(pfa=PFACursos.objects.create(
            pfa=PFA.objects.create(ano=2026, ativo=True), oferta_formativa=self.oferta))
        self.client.force_login(self.admin)
        response = self.client.post(reverse('em_secform_formandos_adicionar'), {
            'acao': 'curso_guardar', 'user_ids': [user.pk, ativo.pk],
            'formacao_em_curso': curso.pk, 'diploma_certificado': 'Frequência',
        })
        self.assertEqual(response.status_code, 200)
        user.refresh_from_db()
        ativo.refresh_from_db()
        self.assertEqual(user.pessoa_vinculada_identificacao.situacao_atual_id, self.atual.pk)
        self.assertEqual(ativo.pessoa_vinculada_identificacao.situacao_atual_id, situacao_ativo.pk)

    def test_perfil_e_base_de_dados_rejeitam_inscricao_duplicada(self):
        from django.http import HttpResponse
        from django.db import transaction
        from modulos.pessoas.vinculadas.models import PFA, PFACursos, FormacaoEmCurso, FormandosFormacaoEmCurso
        user = service.guardar_formando(self.form())
        pfa = PFA.objects.create(ano=2026, ativo=True)
        plano = PFACursos.objects.create(pfa=pfa, oferta_formativa=self.oferta, estado='Confirmado')
        curso = FormacaoEmCurso.objects.create(pfa=plano)
        FormandosFormacaoEmCurso.objects.create(user=user, formacao_em_curso=curso)
        with self.assertRaises(IntegrityError), transaction.atomic():
            FormandosFormacaoEmCurso.objects.create(user=user, formacao_em_curso=curso)
        self.client.force_login(self.admin)
        with patch('modulos.gestao.v_views.views_em_secform.render', return_value=HttpResponse()) as render:
            response = self.client.post(reverse('em_secform_formandos_formando_perfil', kwargs={'pk': user.pk}),
                {'formacao_em_curso': curso.pk, 'diploma_certificado': 'Frequência'})
        self.assertEqual(response.status_code, 200)
        form = render.call_args.args[2]['form']
        self.assertIn('já está inscrito', str(form.errors))
        self.assertEqual(FormandosFormacaoEmCurso.objects.filter(user=user, formacao_em_curso=curso).count(), 1)

    def test_associacao_rejeita_pfa_inativo_ids_e_diploma_invalidos(self):
        from modulos.pessoas.vinculadas.models import PFA, PFACursos, FormacaoEmCurso, FormandosFormacaoEmCurso
        user = service.guardar_formando(self.form())
        pfa = PFA.objects.create(ano=2026, ativo=False)
        curso = FormacaoEmCurso.objects.create(pfa=PFACursos.objects.create(pfa=pfa, oferta_formativa=self.oferta))
        self.client.force_login(self.admin)
        url = reverse('em_secform_formandos_adicionar')
        data = {'acao': 'curso_guardar', 'user_ids': [user.pk], 'formacao_em_curso': curso.pk, 'diploma_certificado': 'Frequência'}
        self.assertEqual(self.client.post(url, data).status_code, 400)
        pfa.ativo = True
        pfa.save()
        self.assertEqual(self.client.post(url, {**data, 'user_ids': [99999999]}).status_code, 400)
        self.assertEqual(self.client.post(url, {**data, 'diploma_certificado': ''}).status_code, 400)
        self.assertFalse(FormandosFormacaoEmCurso.objects.exists())

    def test_cursos_associacao_so_pfas_ativos_ordenados_por_inicio(self):
        from modulos.pessoas.vinculadas.models import PFA, PFACursos, FormacaoEmCurso
        from modulos.gestao.v_views.views_em_secform_formandos import _cursos_disponiveis
        pfa = PFA.objects.create(ano=2026, ativo=True)
        antigo = FormacaoEmCurso.objects.create(pfa=PFACursos.objects.create(pfa=pfa, oferta_formativa=self.oferta, data_inicio='2026-01-01'))
        recente = FormacaoEmCurso.objects.create(pfa=PFACursos.objects.create(pfa=pfa, oferta_formativa=self.oferta, data_inicio='2026-11-09'))
        inativo = PFA.objects.create(ano=2025, ativo=False)
        FormacaoEmCurso.objects.create(pfa=PFACursos.objects.create(pfa=inativo, oferta_formativa=self.oferta, data_inicio='2027-01-01'))
        self.assertEqual(list(_cursos_disponiveis().values_list('pk', flat=True)), [recente.pk, antigo.pk])

    def test_regime_qp_apenas_quando_exclusivo_do_posto(self):
        qp = service.FormasPrestacaoServico.objects.create(abreviatura='QP')
        posto = service.PostosCategoriasCivis.objects.create(abreviatura='CAP', extenso='Capitão', situacao_geral=self.geral)
        qp.postos_categorias_civis.add(posto)
        def extrair(texto):
            return service.extrair_candidatos(service.ler_fonte(texto=texto),
                list(service.PostosCategoriasCivis.objects.all()),
                list(service.FormasPrestacaoServico.objects.prefetch_related('postos_categorias_civis')))[0][0]
        self.assertEqual(extrair('CAP NIM 01234567, ANA SOUSA')['forma_prestacao_servico'], qp.pk)
        self.assertEqual(extrair('SOLD NIM 01234567, ANA SOUSA')['forma_prestacao_servico'], '')
        self.assertEqual(extrair('SOLD RC NIM 01234567, ANA SOUSA')['forma_prestacao_servico'], self.forma.pk)
        self.assertEqual(extrair('NIM,Nome,Posto,Regime\n01234567,ANA SOUSA,CAP,DESCONHECIDO')['forma_prestacao_servico'], '')
        self.forma.postos_categorias_civis.add(posto)
        self.assertEqual(extrair('CAP NIM 01234567, ANA SOUSA')['forma_prestacao_servico'], '')

    def test_importacao_prefere_posto_e_data_escolhidos_em_existente(self):
        from bs4 import BeautifulSoup
        user = service.guardar_formando(self.form())
        posto = service.PostosCategoriasCivis.objects.create(abreviatura='2Cb', extenso='Segundo cabo', situacao_geral=self.geral)
        self.client.force_login(self.admin)
        response = self.client.post(reverse('em_secform_formandos_adicionar'), {
            'acao': 'analisar', 'texto': '2Cb RC NIM 01234567, ANA MARIA SOUSA', 'data_comum': '2026-11-15'})
        row = BeautifulSoup(response.json()['registos'], 'html.parser')
        self.assertEqual(row.select_one('[name="posto_categoria_civil"] option[selected]')['value'], str(posto.pk))
        self.assertEqual(row.select_one('[name="data_colocacao_subunidade"]')['value'], '2026-11-15')
        user.refresh_from_db()
        self.assertEqual(user.pessoa_vinculada_identificacao.posto_categoria_civil_id, self.posto.pk)

    def test_pagina_disponibiliza_linha_manual_vazia(self):
        from bs4 import BeautifulSoup
        from django.http import HttpResponse
        from django.template.loader import render_to_string
        self.client.force_login(self.admin)
        with patch('modulos.gestao.v_views.views_em_secform_formandos.render', return_value=HttpResponse()) as render:
            self.client.get(reverse('em_secform_formandos_adicionar'))
        form = render.call_args.args[2]['form_manual']
        html = render_to_string('gestao/em/secform/formandos/gestao/_linha.html', {'form': form, 'manual': True})
        row = BeautifulSoup(html, 'html.parser').select_one('tr')
        for name in ('nim', 'nome', 'apelido_em_uso', 'data_colocacao_subunidade'):
            self.assertEqual(row.select_one('[name="' + name + '"]').get('value', ''), '')
        self.assertEqual(row.select_one('[name="situacao_atual"]')['value'], str(self.atual.pk))
        self.assertEqual(row.select_one('[name="unidade_estabelecimento_orgao"]')['value'], str(self.unidade.pk))

    def test_erro_de_colocacao_reverte_conta_e_perfis(self):
        original = service.PessoaVinculadaColocacaoGeral.save
        def falha_apos_preenchimento(instance, *args, **kwargs):
            if instance.unidade_estabelecimento_orgao_id:
                raise IntegrityError('falha')
            return original(instance, *args, **kwargs)
        with patch.object(service.PessoaVinculadaColocacaoGeral, 'save', falha_apos_preenchimento):
            with self.assertRaises(IntegrityError):
                service.guardar_formando(self.form())
        self.assertFalse(User.objects.filter(username='01234567').exists())

    def test_nao_cria_duplicado(self):
        service.guardar_formando(self.form())
        with self.assertRaises(service.ValidationError):
            service.guardar_formando(self.form())
        self.assertEqual(User.objects.filter(username='01234567').count(), 1)

    def test_editar_preserva_acesso_e_conta_administrativa(self):
        user = service.guardar_formando(self.form())
        service.PessoaVinculada.objects.filter(user=user).update(acesso_a_aplicacao=False, conta_administrativa=True)
        data = self.dados()
        data['apelido_em_uso'] = 'MARIA'
        form = service.FormandoImportacaoForm(data, existente=True)
        self.assertTrue(form.is_valid(), form.errors)
        edited = service.guardar_formando(form, user.pk)
        self.assertFalse(edited.pessoa_vinculada.acesso_a_aplicacao)
        self.assertTrue(edited.pessoa_vinculada.conta_administrativa)
        self.assertEqual(edited.pessoa_vinculada.apelido_em_uso, 'MARIA')

    def test_atualizacao_bloqueia_identificacao_sem_join_opcional(self):
        from django.db import connection
        from django.test.utils import CaptureQueriesContext
        user = service.guardar_formando(self.form())
        form = service.FormandoImportacaoForm(self.dados(), existente=True)
        self.assertTrue(form.is_valid(), form.errors)
        with CaptureQueriesContext(connection) as queries:
            service.guardar_formando(form, user.pk)
        table = service.PessoaVinculadaIdentificacao._meta.db_table
        consultas = [q['sql'] for q in queries.captured_queries
                     if q['sql'].startswith('SELECT') and ('FROM "' + table + '"') in q['sql']]
        self.assertTrue(consultas)
        # A primeira leitura é a que bloqueia a identificação para revalidar Ativo.
        # PostgreSQL recusa FOR UPDATE se esta consulta tiver um join opcional.
        self.assertNotIn('LEFT OUTER JOIN', consultas[0])

    def test_validacao_relacoes_e_campos_obrigatorios(self):
        data = self.dados()
        data['genero'] = ''
        outra = service.SituacoesGerais.objects.create(situacao_geral='Civil')
        data['situacao_geral'] = outra.pk
        form = service.FormandoImportacaoForm(data)
        self.assertFalse(form.is_valid())
        self.assertIn('genero', form.errors)
        self.assertIn('posto_categoria_civil', form.errors)

    def test_subunidade_nao_e_editavel_nem_alterada_por_post(self):
        from modulos.administracao.models import Subunidades
        subunidade = Subunidades.objects.create(extenso='Subunidade original', abreviatura='ORIG')
        outra = Subunidades.objects.create(extenso='Outra subunidade', abreviatura='OUTRA')
        user = service.guardar_formando(self.form())
        service.PessoaVinculadaColocacaoGeral.objects.filter(user=user).update(subunidade=subunidade)
        data = {**self.dados(), 'subunidade': outra.pk}
        form = service.FormandoImportacaoForm(data, existente=True)
        self.assertNotIn('subunidade', form.fields)
        self.assertTrue(form.is_valid(), form.errors)
        edited = service.guardar_formando(form, user.pk)
        self.assertEqual(edited.pessoa_vinculada_colocacao.subunidade_id, subunidade.pk)

    def test_ativos_listados_sem_edicao_e_endpoints_bloqueados(self):
        user = service.guardar_formando(self.form())
        ativo = service.SituacoesAtuais.objects.create(situacao_atual='Ativo')
        service.PessoaVinculadaIdentificacao.objects.filter(user=user).update(situacao_atual=ativo)
        self.client.force_login(self.admin)
        url = reverse('em_secform_formandos_adicionar')
        result = self.client.post(url, {'acao': 'analisar', 'texto': 'SOLD RC NIM 01234567, ANA MARIA SOUSA'}).json()
        self.assertIn('01234567', result['registos'])
        self.assertIn('Só consulta', result['registos'])
        self.assertNotIn('sf-guardar', result['registos'])
        self.assertNotIn('sf-candidato', result['registos'])
        from bs4 import BeautifulSoup
        locked = BeautifulSoup(result['registos'], 'html.parser')
        self.assertTrue(all(field.has_attr('disabled') for field in locked.select('input, select')))
        for acao in ('editar', 'guardar'):
            # Nem um pedido que tente voltar a pôr Adido pode editar um Ativo.
            response = self.client.post(url, {**self.dados(), 'acao': acao, 'user_id': user.pk, 'nome': 'ALTERADO'})
            self.assertEqual(response.status_code, 403)
            self.assertIn('Ativos', response.json()['message'])
        user.refresh_from_db()
        self.assertEqual(user.pessoa_vinculada.nome, 'ANA MARIA SOUSA')
        self.assertEqual(user.pessoa_vinculada_identificacao.situacao_atual_id, ativo.pk)

    def test_situacao_ativa_revalidada_depois_de_validar_formulario(self):
        user = service.guardar_formando(self.form())
        form = service.FormandoImportacaoForm(self.dados(), existente=True)
        self.assertTrue(form.is_valid(), form.errors)
        ativo = service.SituacoesAtuais.objects.create(situacao_atual='Ativo')
        service.PessoaVinculadaIdentificacao.objects.filter(user=user).update(situacao_atual=ativo)
        with self.assertRaises(PermissionDenied):
            service.guardar_formando(form, user.pk)

    def test_formulario_ajax_so_tem_data_de_apresentacao(self):
        user = service.guardar_formando(self.form())
        self.client.force_login(self.admin)
        response = self.client.post(reverse('em_secform_formandos_adicionar'), {'acao': 'editar', 'user_id': user.pk})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('name="subunidade"', response.json()['html'])
        self.assertIn('Data de apresentação na subunidade', response.json()['html'])

    def test_ajax_analisa_sem_gravar_e_move_depois_de_gravar(self):
        self.client.force_login(self.admin)
        url = reverse('em_secform_formandos_adicionar')
        before = User.objects.count()
        response = self.client.post(url, {'acao': 'analisar', 'texto': 'SOLD RC NIM 01234567, ANA MARIA SOUSA'})
        self.assertEqual(response.status_code, 200)
        self.assertIn('01234567', response.json()['registos'])
        self.assertIn('sf-candidato', response.json()['registos'])
        self.assertEqual(User.objects.count(), before)
        response = self.client.post(url, {**self.dados(), 'acao': 'guardar'})
        self.assertEqual(response.status_code, 200, response.content)
        self.assertIn('sf-existente', response.json()['html'])
        response = self.client.post(url, {'acao': 'analisar', 'texto': 'SOLD RC NIM 01234567, ANA MARIA SOUSA'})
        self.assertNotIn('sf-candidato', response.json()['registos'])
        self.assertIn('01234567', response.json()['registos'])
        self.assertIn('Atualizar', response.json()['registos'])

    def test_genero_por_defeito_so_em_novos_e_editavel(self):
        from bs4 import BeautifulSoup
        masculino = service.Generos.objects.create(extenso='Masculino')
        existente = service.guardar_formando(self.form())
        self.client.force_login(self.admin)
        url = reverse('em_secform_formandos_adicionar')
        response = self.client.post(url, {'acao': 'analisar', 'texto':
            'SOLD RC NIM 01234567, ANA MARIA SOUSA\nSOLD RC NIM 02345678, MARIA SILVA'})
        self.assertEqual(response.status_code, 200)
        novos = BeautifulSoup(response.json()['registos'], 'html.parser').select_one('.sf-candidato')
        select = novos.select_one('select[name="genero"]')
        self.assertEqual(select.select_one('option[selected]')['value'], str(masculino.pk))
        self.assertFalse(select.has_attr('disabled'))
        self.assertEqual(len(novos.select('.sf-nome-apelido input')), 2)
        self.assertNotIn('U/E/O: Regimento de Transmissões', novos.get_text())
        self.assertNotIn('Situação geral · atual: Adido', novos.get_text())
        existente.refresh_from_db()
        self.assertEqual(existente.pessoa_vinculada.genero_id, self.genero.pk)
        response = self.client.post(url, {'acao': 'editar', 'user_id': existente.pk})
        form = BeautifulSoup(response.json()['html'], 'html.parser')
        self.assertEqual(form.select_one('select[name="genero"] option[selected]')['value'], str(self.genero.pk))
        response = self.client.post(url, {**self.dados(nim='02345678'), 'acao': 'guardar'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(User.objects.get(username='02345678').pessoa_vinculada.genero_id, self.genero.pk)

    def test_lista_unica_mista_mantem_ordem_e_acoes(self):
        from bs4 import BeautifulSoup
        editavel = service.guardar_formando(self.form())
        data = self.dados(nim='03456789')
        form = service.FormandoImportacaoForm(data)
        self.assertTrue(form.is_valid())
        ativo = service.guardar_formando(form)
        situacao = service.SituacoesAtuais.objects.create(situacao_atual='Ativo')
        service.PessoaVinculadaIdentificacao.objects.filter(user=ativo).update(situacao_atual=situacao)
        self.client.force_login(self.admin)
        url = reverse('em_secform_formandos_adicionar')
        response = self.client.post(url, {'acao': 'analisar', 'texto':
            'SOLD RC NIM 02345678, NOVO FORMANDO\nSOLD RC NIM 03456789, ATIVO FORMANDO\nSOLD RC NIM 01234567, EXISTENTE FORMANDO'})
        result = response.json()
        rows = BeautifulSoup(result['registos'], 'html.parser').select('tr')
        self.assertEqual([r['data-nim'] for r in rows], ['02345678', '03456789', '01234567'])
        self.assertEqual(rows[0].select_one('.sf-guardar').get_text(strip=True), 'Inserir')
        self.assertEqual(rows[2].select_one('.sf-guardar').get_text(strip=True), 'Atualizar')
        self.assertEqual(rows[2]['data-user-id'], str(editavel.pk))
        self.assertTrue(all(not el.has_attr('disabled') for el in rows[2].select('input,select')))
        self.assertTrue(rows[1].select('.sf-retirar'))
        self.assertFalse(rows[1].select('.sf-guardar'))
        self.assertTrue(all(el.has_attr('disabled') for el in rows[1].select('input,select')))

    def test_inserir_devolve_linha_atualizavel_sem_duplicar_conta(self):
        from bs4 import BeautifulSoup
        self.client.force_login(self.admin)
        url = reverse('em_secform_formandos_adicionar')
        response = self.client.post(url, {**self.dados(), 'acao': 'guardar'})
        self.assertEqual(response.status_code, 200)
        result = response.json()
        row = BeautifulSoup(result['html'], 'html.parser').select_one('tr')
        self.assertEqual(row['data-user-id'], str(result['id']))
        self.assertEqual(row.select_one('.sf-guardar').get_text(strip=True), 'Atualizar')
        self.assertTrue(row.select('.sf-retirar'))
        response = self.client.post(url, {**self.dados(), 'acao': 'guardar', 'user_id': result['id'], 'apelido_em_uso': 'MARIA'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['id'], result['id'])
        self.assertEqual(User.objects.filter(username='01234567').count(), 1)
        self.assertEqual(User.objects.get(pk=result['id']).pessoa_vinculada.apelido_em_uso, 'MARIA')

    def test_permissoes_e_csrf(self):
        url = reverse('em_secform_formandos_adicionar')
        self.assertEqual(self.client.post(url, {'acao': 'guardar'}).status_code, 302)
        sem_permissao = User.objects.create_user(username='sem-permissao')
        self.client.force_login(sem_permissao)
        self.assertIn('/acesso_negado/', self.client.post(url, {'acao': 'guardar'}).url)
        from django.test import Client
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.admin)
        self.assertEqual(client.post(url, {'acao': 'guardar'}).status_code, 403)
