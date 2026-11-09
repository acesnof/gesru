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
        pfa = PFA.objects.create(ano=2026, ativo=False)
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
