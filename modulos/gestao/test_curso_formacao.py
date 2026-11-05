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

    def certificado_pronto(self):
        from datetime import date
        from modulos.administracao.models import EntidadeAssinaCertificados
        self.curso.p1_data_inicio, self.curso.p1_data_fim = date(2026, 11, 1), date(2026, 11, 5)
        self.curso.save()
        self.inscricao.diploma_certificado = 'Nota Classificativa'
        self.inscricao.numero_diploma_certificado = '001/2026'
        self.inscricao.classificacao = Decimal('17.25')
        self.inscricao.save()
        EntidadeAssinaCertificados.objects.create(pk=1, assina_cmdt=True, cmdt_nome='Comandante de teste', cmdt_posto='Coronel', entidade_que_assina='O Comandante')
        return reverse('em_secform_formandos_formando_diploma_certificado', kwargs={
            'pk': self.user.pk, 'pkk': self.curso.pk, 'pkkk': self.curso.oferta_formativa_id})

    def test_certificado_disponivel_com_campos_guardados_e_duas_folhas(self):
        from bs4 import BeautifulSoup
        url = self.certificado_pronto()
        data = self.client.get(self.url, {'curso': self.curso.pk, 'formato': 'json'}).json()
        tabela = BeautifulSoup(data['html'], 'html.parser')
        link = tabela.select_one('tr[data-id="' + str(self.inscricao.pk) + '"] .cf-certificado')
        self.assertEqual(link['href'], url)
        self.assertEqual(link['target'], '_blank')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        preview = BeautifulSoup(response.content, 'html.parser')
        self.assertEqual(len(preview.select('.sheet')), 2)
        self.assertFalse(preview.select_one('#print-certificate').has_attr('disabled'))
        self.assertIn('ANA MARIA SOUSA', preview.get_text())
        self.assertNotIn('Exportar Word', preview.get_text())

    def test_certificado_incompleto_nao_imprime_e_classificacao_zero_e_valida(self):
        from modulos.gestao.services.certificados import estado_certificado
        url = self.certificado_pronto()
        self.inscricao.classificacao = Decimal('0.00')
        self.inscricao.save()
        self.assertTrue(estado_certificado(self.inscricao)['url'])
        self.inscricao.numero_diploma_certificado = ''
        self.inscricao.save()
        self.assertTrue(estado_certificado(self.inscricao)['url'])
        response = self.client.get(url)
        self.assertContains(response, 'class="sheet front"')
        self.assertNotContains(response, 'Certificado n.º')
        self.inscricao.classificacao = None
        self.inscricao.save()
        self.assertFalse(estado_certificado(self.inscricao)['url'])
        response = self.client.get(url)
        self.assertContains(response, 'O certificado ainda não está pronto')
        self.assertNotContains(response, 'class="sheet front"')

    def test_preview_rejeita_oferta_de_outro_curso(self):
        self.certificado_pronto()
        oferta = OfertaFormativa.objects.create(designacao='Outra oferta')
        url = reverse('em_secform_formandos_formando_diploma_certificado', kwargs={
            'pk': self.user.pk, 'pkk': self.curso.pk, 'pkkk': oferta.pk})
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_melhor_classificado_independe_da_opcao_da_oferta_e_recalcula_apos_guardar(self):
        from bs4 import BeautifulSoup
        self.certificado_pronto()
        self.segunda.diploma_certificado = 'Nota Classificativa'
        self.segunda.classificacao = Decimal('18.50')
        self.segunda.save()
        def lista():
            return BeautifulSoup(self.client.get(self.url, {'curso': self.curso.pk, 'formato': 'json'}).json()['html'], 'html.parser')
        links = lista().select('.cf-melhor-certificado[href]')
        self.assertEqual(len(links), 1)
        self.assertEqual(links[0].find_parent('tr')['data-id'], str(self.segunda.pk))
        oferta = self.curso.oferta_formativa
        oferta.com_certificado_melhor_classificado = True
        oferta.save()
        links = lista().select('.cf-melhor-certificado[href]')
        self.assertEqual(len(links), 1)
        self.assertEqual(links[0].find_parent('tr')['data-id'], str(self.segunda.pk))
        self.assertTrue(links[0].select_one('.fa-star'))
        response = self.post([self.dados(classificacao='19.00', diploma_certificado='Nota Classificativa')])
        self.assertEqual(response.status_code, 200)
        estados = response.json()['certificados']
        self.assertTrue(estados[str(self.inscricao.pk)]['melhor_url'])
        self.assertFalse(estados[str(self.segunda.pk)]['melhor_url'])

    def test_melhor_classificado_empates_sem_nota_e_cursos_diferentes(self):
        from modulos.gestao.services.certificados import certificado_melhor_classificado
        self.certificado_pronto()
        oferta = self.curso.oferta_formativa
        oferta.com_certificado_melhor_classificado = True
        oferta.save()
        self.segunda.classificacao = self.inscricao.classificacao
        self.segunda.diploma_certificado = 'Nota Classificativa'
        self.segunda.save()
        self.estranha.classificacao = Decimal('20.00')
        self.estranha.diploma_certificado = 'Nota Classificativa'
        self.estranha.save()
        self.inscricao.refresh_from_db()
        self.segunda.refresh_from_db()
        self.assertTrue(certificado_melhor_classificado(self.inscricao))
        self.assertTrue(certificado_melhor_classificado(self.segunda))
        self.segunda.classificacao = None
        self.assertFalse(certificado_melhor_classificado(self.segunda))
        self.segunda.classificacao = Decimal('20.00')
        self.segunda.diploma_certificado = 'Frequência'
        self.assertFalse(certificado_melhor_classificado(self.segunda))

    def test_view_melhor_classificado_revalida_nota_e_inscricao_do_curso(self):
        self.certificado_pronto()
        oferta = self.curso.oferta_formativa
        oferta.com_certificado_melhor_classificado = True
        oferta.save()
        url = reverse('em_secform_formandos_formando_diploma_certificado_melhor_classificado_geral', kwargs={
            'pk': self.user.pk, 'pkk': self.curso.pk, 'pkkk': oferta.pk})
        with patch('modulos.gestao.v_views.views_em_secform.render', return_value=HttpResponse()) as render:
            self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(render.call_args.args[2]['formando_em_curso'].pk, self.inscricao.pk)
        self.assertEqual(render.call_args.args[1], 'gestao/em/secform/formandos/formando/certificado_preview.html')
        self.assertTrue(render.call_args.args[2]['melhor_classificado'])
        response = self.client.get(url)
        self.assertContains(response, 'A4 landscape')
        self.assertContains(response, 'foi o melhor classificado do')
        self.assertContains(response, 'btn btn-print')
        self.assertNotContains(response, 'sheet-footer')
        from bs4 import BeautifulSoup
        self.assertEqual(len(BeautifulSoup(response.content, 'html.parser').select('.sheet')), 1)
        self.segunda.diploma_certificado = 'Nota Classificativa'
        self.segunda.classificacao = Decimal('19.00')
        self.segunda.save()
        self.assertEqual(self.client.get(url).status_code, 403)
