from datetime import date
from pathlib import Path
import re
from unittest.mock import patch
from django.contrib.auth.models import User, Group
from django.test import TestCase
from django.urls import reverse
from modulos.administracao.models import PostosCategoriasCivis, Subunidades, FormandosUEOOrigem
from modulos.pessoas.vinculadas.models import (PFA, PFACursos, OfertaFormativa, FormacaoEmCurso,
    FormandosFormacaoEmCurso, FormandosPerfil, PessoaNaoVinculada)
from modulos.gestao.services.listagem_formandos import inscricoes_no_dia, linhas_listagem


class ListagemFormandosTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        for template in Path('templates').rglob('*.html'):
            for name in re.findall(r'''has_group:['"]([^'"]+)['"]''', template.read_text(encoding='utf-8')):
                Group.objects.get_or_create(name=name)
        cls.admin = User.objects.create_user(username='admin-listagem')
        cls.admin.groups.add(Group.objects.get(name='ADMIN Administradores'))
        cls.cap = PostosCategoriasCivis.objects.create(abreviatura='CAP', ordem=1)
        cls.sold = PostosCategoriasCivis.objects.create(abreviatura='SOLD', ordem=2)
        pfa = PFA.objects.create(ano=2026, ativo=True)
        cls.cursos = []
        for nome in ('Alfa', 'Zulu'):
            plano = PFACursos.objects.create(pfa=pfa, oferta_formativa=OfertaFormativa.objects.create(designacao=nome),
                data_inicio=date(2026,11,9), data_fim=date(2026,11,20))
            cls.cursos.append(FormacaoEmCurso.objects.create(pfa=plano, codigo_curso=nome))
        cls.inscricoes = []
        for index, (nome, posto, curso) in enumerate((('ZULU NOME', cls.cap, cls.cursos[0]),
                ('ANA NOME', cls.cap, cls.cursos[0]), ('ABEL NOME', cls.sold, cls.cursos[0]),
                ('AAA NOME', cls.cap, cls.cursos[1]))):
            user = User.objects.create_user(username=f'0000000{index}')
            pessoa = user.pessoa_vinculada
            pessoa.nome = nome
            pessoa.save()
            identificacao = user.pessoa_vinculada_identificacao
            identificacao.posto_categoria_civil = posto
            identificacao.save()
            cls.inscricoes.append(FormandosFormacaoEmCurso.objects.create(user=user, formacao_em_curso=curso))

    def setUp(self):
        self.client.force_login(self.admin)
        self.url = reverse('em_secform_formacao_formandos_listagem_geral')

    def test_ordem_curso_posto_e_nome_sem_antiguidade(self):
        result = list(inscricoes_no_dia(date(2026,11,10)).values_list('pk', flat=True))
        self.assertEqual(result, [self.inscricoes[i].pk for i in (1,0,2,3)])

    def test_inicio_fim_inclusivos_e_exclusao_de_abates(self):
        for dia in (date(2026,11,9), date(2026,11,20)):
            self.assertEqual(inscricoes_no_dia(dia).count(), 4)
        for dia in (date(2026,11,8), date(2026,11,21)):
            self.assertFalse(inscricoes_no_dia(dia).exists())
        FormandosFormacaoEmCurso.objects.filter(pk=self.inscricoes[0].pk).update(aumento_abate='Abate')
        self.assertEqual(inscricoes_no_dia(date(2026,11,10)).count(), 3)

    def test_abertura_usa_hoje_e_filtra_curso(self):
        with patch('django.utils.timezone.localdate', return_value=date(2026,11,10)):
            response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['data_pesquisa'], '2026-11-10')
        self.assertEqual(len(response.context['linhas']), 4)
        response = self.client.get(self.url, {'data':'2026-11-10', 'curso':self.cursos[1].pk})
        self.assertEqual([r['inscricao'].pk for r in response.context['linhas']], [self.inscricoes[3].pk])
        self.assertContains(response, 'lg-pesquisa')

    def test_periodos_proprios_sem_pfa_nao_incluem_intervalo_sem_formacao(self):
        curso = FormacaoEmCurso.objects.create(oferta_formativa=OfertaFormativa.objects.create(designacao='Periodos'),
            p1_data_inicio=date(2026,11,1), p1_data_fim=date(2026,11,2),
            p2_data_inicio=date(2026,11,9), p2_data_fim=date(2026,11,11))
        inscricao = FormandosFormacaoEmCurso.objects.create(user=self.inscricoes[0].user, formacao_em_curso=curso)
        self.assertIn(inscricao.pk, inscricoes_no_dia(date(2026,11,10)).values_list('pk',flat=True))
        self.assertFalse(inscricoes_no_dia(date(2026,11,5)).filter(pk=inscricao.pk).exists())

    def test_origem_e_subunidade_sem_consultas_por_linha(self):
        inscricao = self.inscricoes[0]
        subunidade = Subunidades.objects.create(abreviatura='CCS')
        colocacao = inscricao.user.pessoa_vinculada_colocacao
        colocacao.subunidade = subunidade
        colocacao.save()
        origem = FormandosUEOOrigem.objects.create(nome='Unidade de origem', abreviatura='UO')
        FormandosPerfil.objects.create(user=inscricao.user, ueo=origem, observacoes='Informacao do perfil')
        with self.assertNumQueries(2):
            rows = linhas_listagem(inscricoes_no_dia(date(2026,11,10)))
        row = next(r for r in rows if r['inscricao'].pk == inscricao.pk)
        self.assertEqual(row['subunidade'].abreviatura, 'CCS')
        self.assertEqual(row['unidade_abreviatura'], 'UO')
        self.assertEqual(row['perfil'].observacoes, 'Informacao do perfil')

    def test_pessoas_nao_vinculadas_tambem_sao_listadas(self):
        pessoa = PessoaNaoVinculada.objects.create(nome='EXTERNO NOME', nim='141174-J', posto_categoria_civil=self.cap)
        inscricao = FormandosFormacaoEmCurso.objects.create(user_nao_vinculado=pessoa, formacao_em_curso=self.cursos[0])
        row = next(r for r in linhas_listagem(inscricoes_no_dia(date(2026,11,10))) if r['inscricao'].pk == inscricao.pk)
        self.assertIn('141174-J', row['identificacao'])
        self.assertIn('EXTERNO NOME', row['identificacao'])

    def test_filtros_invalidos_sem_resultados_e_permissoes(self):
        for filtros in ({'data':'invalida'}, {'curso':'invalido'}, {'curso':'99999999'}):
            response = self.client.get(self.url, filtros)
            self.assertTrue(response.context['erro'])
            self.assertEqual(response.context['linhas'], [])
        self.client.logout()
        self.assertEqual(self.client.get(self.url).status_code, 302)
        user = User.objects.create_user(username='sem-acesso-lista')
        self.client.force_login(user)
        self.assertEqual(self.client.get(self.url).status_code, 302)

    def test_filtro_curso_independente_da_data_e_apenas_pfa_ativo(self):
        curso = self.cursos[0]
        plano = curso.pfa
        plano.data_inicio, plano.data_fim = date(2025,1,1), date(2025,1,15)
        plano.save()
        self.inscricoes[0].aumento_abate = 'Abate'
        self.inscricoes[0].save()
        with patch('django.utils.timezone.localdate', return_value=date(2026,11,10)):
            response = self.client.get(self.url)
            self.assertEqual(len(response.context['linhas']), 1)
            self.assertIn(str(curso.pk), {c['id'] for c in response.context['cursos']})
            response = self.client.get(self.url, {'curso':curso.pk, 'data':'invalida'})
            self.assertEqual(len(response.context['linhas']), 3)
            self.assertFalse(response.context['erro'])
            self.assertEqual(response.context['linhas'][0]['inscricao'].inicio_listagem, date(2025,1,1))
        pfa = plano.pfa
        pfa.ativo = False
        pfa.save()
        response = self.client.get(self.url, {'curso':curso.pk})
        self.assertTrue(response.context['erro'])
        self.assertEqual(response.context['linhas'], [])

    def test_pesquisa_nim_com_perfil_sem_perfil_e_pessoa_inexistente(self):
        user = self.inscricoes[0].user
        query = {'acao':'procurar_nim', 'nim':user.username}
        response = self.client.get(self.url, query)
        self.assertEqual(response.json()['estado'], 'sem_perfil')
        self.assertNotIn('url', response.json())
        FormandosPerfil.objects.create(user=user)
        response = self.client.get(self.url, query)
        self.assertEqual(response.json()['estado'], 'com_perfil')
        self.assertEqual(response.json()['url'], reverse('em_secform_formacao_formandos_perfil_individual', kwargs={'pk':user.pk}))
        response = self.client.get(self.url, {'acao':'procurar_nim','nim':'NAO-EXISTE'})
        self.assertEqual(response.json()['estado'], 'nao_existe')
        self.assertNotIn('url', response.json())
        self.assertEqual(self.client.get(self.url, {'acao':'procurar_nim','nim':' '}).status_code, 400)

    def test_pesquisa_nim_externo_e_formatos_livres(self):
        pessoa = PessoaNaoVinculada.objects.create(nome='EXTERNO', nim='141174-J')
        FormandosPerfil.objects.create(user_nao_vinculado=pessoa)
        response = self.client.get(self.url, {'acao':'procurar_nim','nim':'141174-j'})
        self.assertEqual(response.json()['estado'], 'com_perfil')
        self.assertEqual(response.json()['url'], reverse('em_secform_formacao_formandos_perfil_individual_externo', kwargs={'pk':pessoa.pk}))

    def test_dropdown_ordena_por_inicio_descendente_e_id_descendente(self):
        plano = self.cursos[0].pfa
        plano.data_inicio = date(2027, 1, 1)
        plano.save()
        response = self.client.get(self.url)
        self.assertEqual(response.context['cursos'][0]['id'], str(self.cursos[0].pk))
        plano.data_inicio = self.cursos[1].pfa.data_inicio
        plano.save()
        response = self.client.get(self.url)
        self.assertEqual([c['id'] for c in response.context['cursos']],
                         [str(c.pk) for c in sorted(self.cursos, key=lambda c: c.pk, reverse=True)])

    def test_alerta_pendentes_e_regularizacao_ajax(self):
        from modulos.pessoas.vinculadas.models import FormandosControloRequisicoes
        inscricao = self.inscricoes[0]
        plano = inscricao.formacao_em_curso.pfa
        plano.data_inicio, plano.data_fim = date(2025,1,1), date(2025,1,15)
        plano.save()
        req = FormandosControloRequisicoes.objects.create(inscricao=inscricao,
            cartao_acesso=True, numero_cartao=111, ca_data_entrega=date(2025,1,1),
            cartao_parqueamento=True, cp_data_entrega=date(2025,1,1), marca_modelo='CARRO', matricula='AA-00-AA')
        response = self.client.get(self.url)
        self.assertEqual(response.context['total_pendentes'], 1)
        response = self.client.get(self.url, {'pendentes':'1'})
        self.assertEqual([r['inscricao'].pk for r in response.context['linhas']], [inscricao.pk])
        endpoint = self.url + '?acao=requisicao&inscricao=' + str(inscricao.pk)
        response = self.client.get(endpoint)
        self.assertIn('lg-requisicao-form', response.json()['html'])
        self.assertNotIn('classificacao', response.json()['html'])
        invalid = self.client.post(endpoint, {'cartao_acesso':'on'})
        self.assertFalse(invalid.json()['ok'])
        req.refresh_from_db()
        self.assertFalse(req.ca_devolvido)
        data = {'cartao_acesso':'on','numero_cartao':111,'ca_data_entrega':'2025-01-01',
            'ca_devolvido':'on','ca_data_devolvido':'2025-01-16','cartao_parqueamento':'on',
            'cp_data_entrega':'2025-01-01','marca_modelo':'carro','matricula':'aa-00-aa'}
        self.assertTrue(self.client.post(endpoint, data).json()['ok'])
        self.assertEqual(self.client.get(self.url, {'pendentes':'1'}).context['total_pendentes'], 1)
        data.update(cp_devolvido='on', cp_data_devolvido='2025-01-16')
        self.assertTrue(self.client.post(endpoint, data).json()['ok'])
        response = self.client.get(self.url, {'pendentes':'1'})
        self.assertEqual(response.context['linhas'], [])
        self.assertEqual(response.context['total_pendentes'], 0)
        self.assertNotContains(response, 'id="lg-alerta-pendentes"')
        req.refresh_from_db()
        self.assertTrue(req.cp_devolvido)
        self.assertEqual(req.marca_modelo, 'CARRO')
        self.assertEqual(req.matricula, 'AA-00-AA')
        pfa = plano.pfa
        pfa.ativo = False
        pfa.save()
        self.assertEqual(self.client.get(endpoint).status_code, 404)

    def test_gestao_cartoes_intervalo_disponibilidade_e_alerta_vazio(self):
        from modulos.pessoas.vinculadas.models import FormandosControloRequisicoes, FormandosGestaoCartoes
        from modulos.gestao.services.cartoes_formandos import disponibilidade_cartoes
        gerir = self.url + '?acao=cartoes_gerir'
        grelha = self.url + '?acao=cartoes_disponibilidade'
        self.assertContains(self.client.get(self.url), 'lg-cartoes')
        self.assertNotContains(self.client.get(self.url), 'id="lg-alerta-pendentes"')
        self.assertFalse(disponibilidade_cartoes()['configurado'])
        self.assertFalse(self.client.post(gerir, {'numero_inicial':10,'numero_final':1}).json()['ok'])
        self.assertFalse(self.client.post(gerir, {'numero_inicial':0,'numero_final':10}).json()['ok'])
        self.assertTrue(self.client.post(gerir, {'numero_inicial':1,'numero_final':3}).json()['ok'])
        self.assertEqual(FormandosGestaoCartoes.objects.count(), 1)
        plano = self.cursos[0].pfa
        plano.data_inicio, plano.data_fim = date(2025,1,1), date(2025,1,15)
        plano.save()
        FormandosControloRequisicoes.objects.create(inscricao=self.inscricoes[0], cartao_acesso=True,
            numero_cartao=1, ca_data_entrega=date(2025,1,1))
        FormandosControloRequisicoes.objects.create(inscricao=self.inscricoes[3], cartao_acesso=True,
            numero_cartao=2, ca_data_entrega=date(2026,11,9))
        with patch('django.utils.timezone.localdate', return_value=date(2026,11,10)):
            dados = disponibilidade_cartoes()
            self.assertEqual([c['estado'] for c in dados['cartoes']], ['falta','uso','livre'])
            self.assertEqual((dados['em_falta'],dados['em_uso'],dados['livres']), (1,1,1))
            self.assertIn('ZULU NOME', dados['cartoes'][0]['titulo'])
            self.assertIn('01/01/2025', dados['cartoes'][0]['titulo'])
            self.assertIn('Alfa', dados['cartoes'][0]['titulo'])
            self.assertIn('gc-falta', self.client.get(grelha).json()['html'])
        self.assertFalse(self.client.post(gerir, {'numero_inicial':2,'numero_final':3}).json()['ok'])
        self.assertEqual(FormandosGestaoCartoes.objects.get().numero_inicial, 1)
        self.assertTrue(self.client.post(gerir, {'numero_inicial':1,'numero_final':1000}).json()['ok'])
        self.assertEqual(FormandosGestaoCartoes.objects.count(), 1)
        self.assertEqual(len(disponibilidade_cartoes(1)['cartoes']), 200)
        self.assertEqual(disponibilidade_cartoes(2)['cartoes'][0]['numero'], 201)
        plano.pfa.ativo = False
        plano.pfa.save()
        self.assertEqual(disponibilidade_cartoes()['cartoes'][0]['estado'], 'falta')
