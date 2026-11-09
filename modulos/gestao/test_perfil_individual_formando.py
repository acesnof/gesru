from datetime import date
from decimal import Decimal
from pathlib import Path
import re
from unittest.mock import patch
from django.contrib.auth.models import User, Group
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase, Client
from django.urls import reverse
from modulos.pessoas.vinculadas.models import (PFA, PFACursos, OfertaFormativa, FormacaoEmCurso,
    FormandosFormacaoEmCurso, FormandosPerfil, FormandosControloRequisicoes, PessoaNaoVinculada)
from modulos.administracao.models import FormandosUEOOrigem
from modulos.gestao.services.perfil_individual_formando import guardar_formacao, RequisicaoForm
from modulos.gestao.services.requisicoes_formandos import resumo_requisicao


class PerfilIndividualTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        for template in Path('templates').rglob('*.html'):
            for name in re.findall(r'''has_group:['"]([^'"]+)['"]''', template.read_text(encoding='utf-8')):
                Group.objects.get_or_create(name=name)
        cls.admin = User.objects.create_user(username='admin-individual')
        cls.admin.groups.add(Group.objects.get(name='ADMIN Administradores'))
        cls.user = User.objects.create_user(username='141174-J')
        pessoa = cls.user.pessoa_vinculada
        pessoa.nome = 'ANA MARIA SOUSA'
        pessoa.save()
        cls.outro = User.objects.create_user(username='OUTRO')
        cls.ueo = FormandosUEOOrigem.objects.create(nome='Unidade de origem', abreviatura='UO')
        cls.perfil = FormandosPerfil.objects.create(user=cls.user, ueo=cls.ueo)
        pfa = PFA.objects.create(ano=2026, ativo=True)
        oferta = OfertaFormativa.objects.create(designacao='Curso de teste')
        cls.inscricoes = []
        for codigo, inicio, fim in (('ANTIGO', date(2026,10,1), date(2026,10,5)),
                ('ATUAL', date(2026,11,1), date(2026,11,15)), ('PROXIMO', date(2026,12,1), date(2026,12,5))):
            curso = FormacaoEmCurso.objects.create(codigo_curso=codigo, pfa=PFACursos.objects.create(
                pfa=pfa, oferta_formativa=oferta, data_inicio=inicio, data_fim=fim))
            cls.inscricoes.append(FormandosFormacaoEmCurso.objects.create(user=cls.user, formacao_em_curso=curso,
                classificacao=Decimal('12.00'), nr_guia_marcha='GM ' + codigo))

    def setUp(self):
        self.client.force_login(self.admin)
        self.url = reverse('em_secform_formacao_formandos_perfil_individual', kwargs={'pk': self.user.pk})

    def dados(self, **extra):
        return {'aproveitamento': 'Com Aproveitamento', 'classificacao': '17.25', 'classificacao_ib': '',
            'diploma_certificado': 'Frequência', 'numero_diploma_certificado': '12',
            'aumento_abate': '', 'aumento_abate_motivo': '', 'data_fim_ib': '', 'data_inicio_ic': '',
            'nr_guia_marcha': 'GM NOVA', 'data_apresentacao': '2026-11-01T09:00',
            'data_fecho': '2026-11-15T17:00', 'guia_marcha_observacoes': 'Observacoes da guia',
            'cartao_acesso': 'on', 'numero_cartao': '12', 'ca_data_entrega': '2026-11-01', **extra}

    def test_destaque_atual_depois_proxima_sem_escrever_no_get(self):
        with patch('django.utils.timezone.localdate', return_value=date(2026,11,9)):
            response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['destaque']['inscricao'].pk, self.inscricoes[1].pk)
        self.assertEqual(len(response.context['historico']), 3)
        self.assertFalse(FormandosControloRequisicoes.objects.exists())
        with patch('django.utils.timezone.localdate', return_value=date(2026,11,20)):
            response = self.client.get(self.url)
        self.assertEqual(response.context['destaque']['inscricao'].pk, self.inscricoes[2].pk)

    def test_guia_classificacao_e_requisicao_isoladas_por_inscricao(self):
        response = self.client.post(self.url, {'acao': 'formacao', 'inscricao_id': self.inscricoes[1].pk, **self.dados()})
        self.assertEqual(response.status_code, 302)
        atual = FormandosFormacaoEmCurso.objects.get(pk=self.inscricoes[1].pk)
        antigo = FormandosFormacaoEmCurso.objects.get(pk=self.inscricoes[0].pk)
        self.assertEqual(atual.classificacao, Decimal('17.25'))
        self.assertEqual(atual.nr_guia_marcha, 'GM NOVA')
        self.assertEqual(antigo.classificacao, Decimal('12.00'))
        self.assertEqual(antigo.nr_guia_marcha, 'GM ANTIGO')
        requisicao = atual.controlo_requisicoes
        self.assertEqual(requisicao.tipo_cartao, 'F')
        self.assertEqual(requisicao.numero_cartao, 12)
        self.perfil.refresh_from_db()
        self.assertFalse(self.perfil.cartao_acesso)

    def test_cartao_duplicado_so_pode_ser_reutilizado_apos_devolucao(self):
        dados = self.dados()
        self.assertTrue(guardar_formacao(self.inscricoes[0].pk, self.user, dados)[2])
        self.assertFalse(guardar_formacao(self.inscricoes[1].pk, self.user, dados)[2])
        req = FormandosControloRequisicoes.objects.get(inscricao=self.inscricoes[0])
        req.ca_devolvido = True
        req.ca_data_devolvido = date(2026,11,5)
        req.save()
        self.assertTrue(guardar_formacao(self.inscricoes[1].pk, self.user, dados)[2])

    def test_validacao_material_e_atomicidade(self):
        invalido = self.dados(ca_devolvido='on', ca_data_devolvido='2026-10-31')
        curso_form, req_form, ok = guardar_formacao(self.inscricoes[1].pk, self.user, invalido)
        self.assertFalse(ok)
        self.assertIn('ca_data_devolvido', req_form.errors)
        self.inscricoes[1].refresh_from_db()
        self.assertEqual(self.inscricoes[1].classificacao, Decimal('12.00'))
        self.assertFalse(FormandosControloRequisicoes.objects.exists())
        form = RequisicaoForm({'cartao_parqueamento': 'on', 'cp_data_entrega': '2026-11-01'})
        self.assertFalse(form.is_valid())
        self.assertIn('marca_modelo', form.errors)
        self.assertIn('matricula', form.errors)

    def test_estados_em_uso_atraso_entregue_e_devolucao_parcial(self):
        inscricao = self.inscricoes[0]
        req = FormandosControloRequisicoes.objects.create(inscricao=inscricao, cartao_acesso=True,
            numero_cartao=1, ca_data_entrega=date(2026,10,1), cartao_parqueamento=True,
            cp_data_entrega=date(2026,10,1), marca_modelo='Marca Modelo', matricula='AA-00-AA')
        self.assertEqual(resumo_requisicao(inscricao, date(2026,10,2))['label'], 'Em uso')
        self.assertEqual(resumo_requisicao(inscricao, date(2026,11,9))['label'], 'Não Entregue')
        req.ca_devolvido = True
        req.save()
        inscricao = FormandosFormacaoEmCurso.objects.select_related('controlo_requisicoes','formacao_em_curso__pfa').get(pk=inscricao.pk)
        resumo = resumo_requisicao(inscricao, date(2026,11,9))
        self.assertEqual(resumo['pendentes'], 1)
        self.assertEqual(resumo['tipo'], 'danger')
        req.cp_devolvido = True
        req.save()
        inscricao = FormandosFormacaoEmCurso.objects.select_related('controlo_requisicoes','formacao_em_curso__pfa').get(pk=inscricao.pk)
        self.assertEqual(resumo_requisicao(inscricao, date(2026,11,9))['label'], 'Entregue')

    def test_banco_garante_tipo_f_e_numero_em_uso_unico(self):
        req = FormandosControloRequisicoes.objects.create(inscricao=self.inscricoes[0], cartao_acesso=True,
            numero_cartao=1, ca_data_entrega=date(2026,10,1))
        with self.assertRaises(IntegrityError), transaction.atomic():
            FormandosControloRequisicoes.objects.filter(pk=req.pk).update(tipo_cartao='X')
        with self.assertRaises(IntegrityError), transaction.atomic():
            FormandosControloRequisicoes.objects.create(inscricao=self.inscricoes[1], cartao_acesso=True, numero_cartao=1)

    def test_perfil_global_individual_preserva_dados_de_cada_curso(self):
        response = self.client.post(self.url, {'acao': 'perfil', 'ueo': self.ueo.pk, 'ramo_fonte': 'Marinha',
            'arma_servico': 'TM', 'proveniencia_aumentos': 'VU', 'tipo_formacao': 'CFS', 'nr_cfs': '12'})
        self.assertEqual(response.status_code, 302)
        self.perfil.refresh_from_db()
        self.assertTrue(self.perfil.cfs)
        self.assertFalse(self.perfil.tpo)
        self.assertEqual(self.perfil.ramo_fonte, 'Marinha')
        self.inscricoes[0].refresh_from_db()
        self.assertEqual(self.inscricoes[0].nr_guia_marcha, 'GM ANTIGO')

    def test_edicao_de_historico_e_bloqueio_de_inscricao_alheia(self):
        response = self.client.get(self.url, {'inscricao': self.inscricoes[0].pk})
        self.assertEqual(response.context['selecionada']['inscricao'].pk, self.inscricoes[0].pk)
        alheia = FormandosFormacaoEmCurso.objects.create(user=self.outro, formacao_em_curso=self.inscricoes[1].formacao_em_curso)
        self.assertEqual(self.client.get(self.url, {'inscricao':alheia.pk}).status_code, 404)
        self.assertEqual(self.client.post(self.url, {'acao':'formacao','inscricao_id':alheia.pk,**self.dados()}).status_code,404)

    def test_listagem_mostra_cartoes_e_estado(self):
        guardar_formacao(self.inscricoes[1].pk, self.user, self.dados())
        with patch('django.utils.timezone.localdate', return_value=date(2026,11,9)):
            response = self.client.get(reverse('em_secform_formacao_formandos_listagem_geral'))
        self.assertContains(response, 'F12')
        self.assertContains(response, 'Em uso')
        self.assertContains(response, self.url)
        with patch('django.utils.timezone.localdate', return_value=date(2026,12,9)):
            response = self.client.get(reverse('em_secform_formacao_formandos_listagem_geral'), {'data':'2026-11-09'})
        self.assertContains(response, 'Não Entregue')

    def test_relacao_formandos_utiliza_material_da_formacao_selecionada(self):
        guardar_formacao(self.inscricoes[0].pk, self.user, self.dados(numero_cartao='91'))
        guardar_formacao(self.inscricoes[1].pk, self.user, self.dados(numero_cartao='12'))
        response = self.client.get(reverse('em_secform_formandos_relacao'), {
            'formacao': self.inscricoes[1].formacao_em_curso_id, 'por_curso': '1'})
        self.assertEqual(response.status_code, 200)
        from bs4 import BeautifulSoup
        texto = BeautifulSoup(response.content, 'html.parser').select_one('div.landscape').get_text()
        self.assertIn('F12', texto)
        self.assertNotIn('F91', texto)

    def test_permissoes_csrf_e_formando_sem_cursos(self):
        url = reverse('em_secform_formacao_formandos_perfil_individual', kwargs={'pk':self.outro.pk})
        self.assertEqual(self.client.get(url).status_code,200)
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.admin)
        self.assertEqual(client.post(self.url, {'acao':'perfil'}).status_code,403)
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(self.url).status_code,302)

    def test_formando_externo(self):
        externo = PessoaNaoVinculada.objects.create(nome='EXTERNO', nim='12345')
        inscricao = FormandosFormacaoEmCurso.objects.create(user_nao_vinculado=externo, formacao_em_curso=self.inscricoes[1].formacao_em_curso)
        url = reverse('em_secform_formacao_formandos_perfil_individual_externo', kwargs={'pk':externo.pk})
        self.assertEqual(self.client.get(url).status_code,200)
        response = self.client.post(url, {'acao':'formacao','inscricao_id':inscricao.pk,**self.dados()})
        self.assertEqual(response.status_code,302)
        self.assertTrue(FormandosControloRequisicoes.objects.filter(inscricao=inscricao).exists())

    def test_requisicao_impede_apagar_inscricao_e_perder_historico(self):
        from django.db.models.deletion import ProtectedError
        guardar_formacao(self.inscricoes[1].pk, self.user, self.dados())
        with self.assertRaises(ProtectedError):
            self.inscricoes[1].delete()
        response = self.client.post(reverse('em_secform_formandos_adicionar'), {
            'acao': 'curso_retirar', 'user_ids': [self.user.pk],
            'formacao_em_curso': self.inscricoes[1].formacao_em_curso_id})
        self.assertEqual(response.status_code, 409)
        self.assertTrue(FormandosControloRequisicoes.objects.filter(inscricao=self.inscricoes[1]).exists())

    def test_viatura_guardada_em_maiusculas_no_formulario_e_no_modelo(self):
        data = self.dados(cartao_parqueamento='on', cp_data_entrega='2026-11-01',
                          marca_modelo='Volkswagen Golf', matricula='aa-12-bb')
        self.assertTrue(guardar_formacao(self.inscricoes[1].pk, self.user, data)[2])
        requisicao = FormandosControloRequisicoes.objects.get(inscricao=self.inscricoes[1])
        self.assertEqual(requisicao.marca_modelo, 'VOLKSWAGEN GOLF')
        self.assertEqual(requisicao.matricula, 'AA-12-BB')
        requisicao.marca_modelo = 'outra marca'
        requisicao.matricula = 'cc-34-dd'
        requisicao.save()
        requisicao.refresh_from_db()
        self.assertEqual(requisicao.marca_modelo, 'OUTRA MARCA')
        self.assertEqual(requisicao.matricula, 'CC-34-DD')
