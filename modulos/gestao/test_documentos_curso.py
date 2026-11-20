from datetime import date
from pathlib import Path
import re
from urllib.parse import parse_qs, urlsplit
from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse
from bs4 import BeautifulSoup
from modulos.pessoas.vinculadas.models import PFA, PFACursos, OfertaFormativa, FormacaoEmCurso, FormandosFormacaoEmCurso


class DocumentosCursoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        # The shared navigation expects the application's permission groups to exist.
        for template in Path('templates').rglob('*.html'):
            for name in re.findall(r'''has_group:['"]([^'"]+)['"]''', template.read_text(encoding='utf-8')):
                Group.objects.get_or_create(name=name)
        cls.admin = User.objects.create_user(username='admin-documentos')
        cls.admin.groups.add(Group.objects.get(name='ADMIN Administradores'))
        cls.user = User.objects.create_user(username='01508298')
        pessoa = cls.user.pessoa_vinculada
        pessoa.nome, pessoa.apelido_em_uso = 'ANA MARIA SOUSA', 'SOUSA'
        pessoa.save()
        cls.oferta = OfertaFormativa.objects.create(designacao='Curso documental', designacao_abreviada='CD')
        cls.plano = PFACursos.objects.create(pfa=PFA.objects.create(ano=2026, ativo=True),
            oferta_formativa=cls.oferta, numero='01/2026', data_inicio=date(2026, 11, 1), data_fim=date(2026, 11, 30))
        cls.curso = FormacaoEmCurso.objects.create(pfa=cls.plano, codigo_curso='DOC-2026')
        cls.inscricao = FormandosFormacaoEmCurso.objects.create(user=cls.user, formacao_em_curso=cls.curso,
            diploma_certificado='Frequência', aproveitamento='Com Aproveitamento')

    def setUp(self):
        self.client.force_login(self.admin)

    def test_guias_e_administracao_disponiveis_sem_selecao(self):
        response = self.client.get(reverse('em_secform_formandos_curso_formacao'))
        self.assertContains(response, reverse('em_secform_formandos_guias_marcha'))
        self.assertContains(response, reverse('em_secform_ueo_origem'))
        self.assertContains(response, reverse('em_secform_entidade_assina_certificados_editar'))
        self.assertContains(response, 'id="cf-documentos-area" hidden')
        self.assertNotContains(response, 'cf-documentos-data')
        self.assertNotContains(response, 'Os controlos nos cabeçalhos')
        html = BeautifulSoup(response.content, 'html.parser')
        row = html.select_one('.cf-actions-row')
        self.assertIsNotNone(row.select_one('#cf-documentos'))
        self.assertIsNotNone(row.select_one('#cf-guardar-todos'))
        self.assertIsNotNone(row.select_one('#cf-cancelar'))

    def test_documentos_do_curso_preservam_todas_as_variantes(self):
        response = self.client.get(reverse('em_secform_formandos_curso_formacao'),
            {'curso': self.curso.pk, 'formato': 'json'})
        html = BeautifulSoup(response.json()['documentos'], 'html.parser')
        links = html.select('a')
        self.assertEqual(len(links), 10)
        for link in links:
            self.assertEqual(parse_qs(urlsplit(link['href']).query)['formacao'], [str(self.curso.pk)])
            self.assertEqual(parse_qs(urlsplit(link['href']).query)['por_curso'], ['1'])
        self.assertNotIn('CFGC', html.get_text())

    def test_cfgc_mantem_comunicacoes_ib_e_final(self):
        oferta = OfertaFormativa.objects.create(pk=10, designacao='CFGC')
        self.plano.oferta_formativa = oferta
        self.plano.save()
        response = self.client.get(reverse('em_secform_formandos_curso_formacao'),
            {'curso': self.curso.pk, 'formato': 'json'})
        html = BeautifulSoup(response.json()['documentos'], 'html.parser')
        self.assertEqual(len(html.select('a')), 12)
        self.assertIn('CFGC Praças - IB', html.get_text())
        self.assertIn('CFGC Praças - Final', html.get_text())

    def test_todos_os_documentos_renderizam_com_o_modelo_a4(self):
        oferta = OfertaFormativa.objects.create(pk=10, designacao='CFGC')
        self.plano.oferta_formativa = oferta
        self.plano.save()
        response = self.client.get(reverse('em_secform_formandos_curso_formacao'),
            {'curso': self.curso.pk, 'formato': 'json'})
        links = BeautifulSoup(response.json()['documentos'], 'html.parser').select('a')
        for link in links:
            with self.subTest(documento=link.get_text()):
                response = self.client.get(link['href'] + '&data=08%2F11%2F2026+10%3A00')
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'documento_preview.css')
                self.assertContains(response, 'documento_preview.js')
                self.assertIn('secform-document', BeautifulSoup(response.content, 'html.parser').body['class'])
                orientation = 'portrait' if 'comunicacao_servico' in link['href'] or 'relatorio_final' in link['href'] else 'landscape'
                self.assertContains(response, 'size: A4 ' + orientation)
                if 'comunicacao_servico' in link['href']:
                    self.assertContains(response, 'id="export"')
                    self.assertContains(response, 'copyClipboardComunicacaoServico')
                if 'relatorio_final' in link['href']:
                    self.assertTrue('name="proposta_sugestoes"' in response.content.decode())

    def test_documento_de_pfa_arquivado_nao_inclui_outro_curso(self):
        outro = User.objects.create_user(username='FORA-DO-CURSO')
        pessoa = outro.pessoa_vinculada
        pessoa.nome = 'PESSOA DE OUTRO CURSO'
        pessoa.save()
        plano = PFACursos.objects.create(pfa=PFA.objects.create(ano=2025, ativo=True),
            oferta_formativa=self.oferta, data_inicio=self.plano.data_inicio, data_fim=self.plano.data_fim)
        curso = FormacaoEmCurso.objects.create(pfa=plano)
        FormandosFormacaoEmCurso.objects.create(user=outro, formacao_em_curso=curso)
        pfa = self.plano.pfa
        pfa.ativo = False
        pfa.save()
        response = self.client.get(reverse('em_secform_formandos_relacao'),
            {'formacao': self.curso.pk, 'data': '08/11/2026 10:00'})
        self.assertContains(response, self.user.username)
        self.assertNotContains(response, outro.username)

    def test_documentos_por_curso_usam_primeiro_dia_sem_data_manual(self):
        for name in ('em_secform_formandos_relacao', 'em_secform_formandos_pauta_classificacao_final',
                     'em_secform_formandos_formacao_mapa_ci1_inicial', 'em_secform_formandos_formacao_relatorio_final'):
            with self.subTest(documento=name):
                response = self.client.get(reverse(name), {'formacao': self.curso.pk, 'por_curso': '1',
                                                          'data': '01/01/2000 12:00'})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.context['data_convertida'].date(), self.plano.data_inicio)
                if name == 'em_secform_formandos_formacao_mapa_ci1_inicial':
                    self.assertEqual(response.context['nr_total_formandos'], 1)

    def test_formulario_relatorio_guarda_e_mantem_modo_por_curso(self):
        url = reverse('em_secform_formandos_formacao_relatorio_final') + f'?formacao={self.curso.pk}&por_curso=1'
        response = self.client.get(url)
        html = BeautifulSoup(response.content, 'html.parser')
        form = html.select_one('form.document-report-form')
        self.assertIsNotNone(form)
        values = {}
        for field in form.select('[name]'):
            if field.name == 'select':
                option = field.select_one('option[selected]') or field.select_one('option')
                values[field['name']] = option.get('value', '') if option else ''
            elif field.name == 'textarea':
                values[field['name']] = field.get_text()
            else:
                values[field['name']] = field.get('value', '')
        values.update(objetivos_aprendizagem='foram', objetivos_finais='foram', proposta_sugestoes='Sugestão de teste',
                      codigo_curso='NAO ALTERAR', pfa='')
        response = self.client.post(url, values)
        self.assertEqual(response.status_code, 302, response.context['formacao_form'].errors if response.status_code == 200 else '')
        self.assertIn('por_curso=1', response.url)
        self.curso.refresh_from_db()
        self.assertEqual(self.curso.proposta_sugestoes, 'Sugestão de teste')
        self.assertEqual(self.curso.codigo_curso, 'DOC-2026')
        self.assertEqual(self.curso.pfa_id, self.plano.pk)

    def test_relatorio_rejeita_opcoes_invalidas_sem_gravar(self):
        response = self.client.post(reverse('em_secform_formandos_formacao_relatorio_final') +
            f'?formacao={self.curso.pk}&por_curso=1',
            {'objetivos_aprendizagem': 'invalido', 'objetivos_finais': 'foram', 'proposta_sugestoes': 'Nao guardar'})
        self.assertEqual(response.status_code, 200)
        self.assertIn('objetivos_aprendizagem', response.context['formacao_form'].errors)
        self.curso.refresh_from_db()
        self.assertNotEqual(self.curso.proposta_sugestoes, 'Nao guardar')

    def test_relatorio_exporta_word_com_conteudo_guardado(self):
        from io import BytesIO
        from docx import Document
        self.curso.proposta_sugestoes = 'Proposta para o próximo curso'
        self.curso.save()
        url = reverse('em_secform_formandos_formacao_relatorio_final')
        response = self.client.get(url, {'formacao': self.curso.pk, 'por_curso': '1', 'export': 'docx'})
        self.assertEqual(response.status_code, 200)
        self.assertIn('attachment;', response['Content-Disposition'])
        from urllib.parse import unquote
        self.assertIn('Relatório Final - 1º Curso documental - PFA 2026.docx',
                      unquote(response['Content-Disposition']))
        self.assertIn('wordprocessingml.document', response['Content-Type'])
        document = Document(BytesIO(response.content))
        text = '\n'.join(p.text for p in document.paragraphs)
        self.assertIn('CURSO DOCUMENTAL', text)
        self.assertIn(self.curso.proposta_sugestoes, text)
        self.assertIn('O DIRETOR DE CURSO', document.tables[0].cell(0, 1).text)
        self.assertNotIn('Guardar e atualizar', text)
        self.assertEqual(document.sections[0].header.paragraphs[0].text, 'NÃO CLASSIFICADO')
        footer = document.sections[0].footer
        self.assertEqual(footer.paragraphs[-1].text, 'NÃO CLASSIFICADO')
        self.assertEqual(len(footer.tables), 1)
        contact_text = '\n'.join(cell.text for cell in footer.tables[0].rows[0].cells)
        for value in ('Regimento de Transmissões', 'rt@exercito.pt', '432 000', '228 348 397'):
            self.assertIn(value, contact_text)
        from docx.oxml.ns import qn
        from docx.shared import Pt
        self.assertAlmostEqual(document.sections[0].left_margin.mm, 12, places=1)
        self.assertEqual(document.styles['Normal'].font.size, Pt(9.5))
        self.assertIsNotNone(document.tables[0].cell(1, 1)._tc.tcPr.find(qn('w:tcBorders')))
        page_starts = [p for p in document.paragraphs if p.paragraph_format.page_break_before]
        self.assertEqual(len(page_starts), 1)
        self.assertIn('2. MEIOS DE APOIO À INSTRUÇÃO', page_starts[0].text)
        title = next(p for p in document.paragraphs if 'RELATÓRIO FINAL DO' in p.text)
        self.assertTrue(all(run.bold for run in title.runs if run.text.strip()))
        self.assertGreater(len(document.inline_shapes), 0)

    def test_refeicoes_filtro_na_barra_preserva_curso_e_semana_escolhida(self):
        url = reverse('em_secform_formandos_relacao_refeicoes')
        response = self.client.get(url, {'formacao': self.curso.pk, 'por_curso': '1'})
        html = BeautifulSoup(response.content, 'html.parser')
        form = html.select_one('[data-filter-controls] form.document-filter-form')
        self.assertIsNotNone(form)
        self.assertEqual(form.select_one('[name=formacao]')['value'], str(self.curso.pk))
        self.assertEqual(form.select_one('[name=data]')['value'], '01/11/2026')
        response = self.client.get(url, {'formacao': self.curso.pk, 'data': '16/11/2026'})
        self.assertEqual(response.context['data_convertida'].date(), date(2026, 11, 16))
        self.assertEqual(response.context['data_convertida_m5'].date(), date(2026, 11, 20))
