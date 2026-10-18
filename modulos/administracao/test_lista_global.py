import json
import re
from decimal import Decimal
from datetime import date
from unittest.mock import patch

from django.contrib.auth.models import AnonymousUser, User, Group
from django.test import RequestFactory, TestCase

from modulos.administracao.models import SituacoesAtuais, Subunidades
from modulos.administracao.models import (
    SituacoesGerais, PostosCategoriasCivis, CategoriasMilitares,
    FormasPrestacaoServico, UnidadesEstabelecimentosOrgaos,
)
from django.http import Http404
from django.urls import reverse
from modulos.administracao.views import views
from modulos.pessoas.vinculadas.models import (
    PessoaVinculada, PessoaVinculadaColocacaoGeral, PessoaVinculadaIdentificacao,
)


class ListaGlobalAjaxTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        # Avoid User creation signals: these fixtures only need the three
        # relations used by this screen, not the full personnel record.
        cls.users = User.objects.bulk_create([
            User(username=f'ajax_{i:03d}') for i in range(206)
        ])
        cls.pessoas = PessoaVinculada.objects.bulk_create([
            PessoaVinculada(
                user=user, nome='João Único' if i == 150 else f'Pessoa {i:03d}',
                conta_administrativa=i == 205,
            ) for i, user in enumerate(cls.users)
        ])
        cls.ativo = SituacoesAtuais.objects.create(situacao_atual='Ativo')
        cls.adido = SituacoesAtuais.objects.create(situacao_atual='Adido')
        cls.subunidade = Subunidades.objects.create(abreviatura='Teste', abreviatura_interna='Teste')
        PessoaVinculadaIdentificacao.objects.bulk_create([
            PessoaVinculadaIdentificacao(
                user=user, situacao_atual=cls.ativo if i % 2 else cls.adido,
                data_inicio_situacao=date(2020, 1, 1),
            ) for i, user in enumerate(cls.users)
        ])
        PessoaVinculadaColocacaoGeral.objects.bulk_create([
            PessoaVinculadaColocacaoGeral(
                user=user, subunidade=cls.subunidade if i % 2 else None,
                data_colocacao_subunidade=date(2026, 1, 2) if i % 3 else None,
                data_colocacao_btm=date(2020, 2, 3),
                data_colocacao_unidade_estabelecimento_orgao=date(2019, 4, 5),
            ) for i, user in enumerate(cls.users)
        ])

    def setUp(self):
        self.factory = RequestFactory()
        self.view = views.admin_pessoas_vinculadas_lista_global.__wrapped__.__wrapped__

    def get(self, **params):
        request = self.factory.get('/lista/', params, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        response = self.view(request)
        self.assertEqual(response.status_code, 200)
        return json.loads(response.content)

    def ids(self, **params):
        return set(self.get(selecionar_todos='1', **params)['ids'])

    def test_paginacao_e_pesquisa_global_sem_acentos(self):
        primeira = self.get()
        segunda = self.get(page=2)
        self.assertEqual(primeira['total_filtrado'], 205)
        self.assertEqual(primeira['html'].count('data-pv-row="1"'), 100)
        self.assertEqual(segunda['inicio'], 101)
        self.assertEqual(self.get(page=3)['html'].count('data-pv-row="1"'), 5)
        self.assertEqual(self.get(q='JOAO unico')['total_filtrado'], 1)
        # This person is beyond the first 100 sorted results.
        self.assertEqual(self.ids(q='ajax_200'), {self.pessoas[200].pk})
        self.assertEqual(self.get(q='02/01/2026')['total_filtrado'], 136)

    def test_pares_de_filtros_e_combinacoes(self):
        todos = self.ids()
        for com, sem in [
            ('com_subunidade', 'sem_subunidade'),
            ('com_data_subunidade', 'sem_data_subunidade'),
            ('com_curso', 'sem_curso'),
        ]:
            with self.subTest(com=com):
                a, b = self.ids(**{com: '1'}), self.ids(**{sem: '1'})
                self.assertFalse(a & b)
                self.assertEqual(a | b, todos)
                self.assertEqual(self.ids(**{com: '1', sem: '1'}), todos)
        self.assertEqual(self.ids(situacoes=[self.ativo.pk], sem_subunidade='1'), set())
        self.assertEqual(self.ids(situacoes=[self.ativo.pk, self.adido.pk]), todos)
        self.assertNotIn(self.pessoas[205].pk, todos)

    def test_selecao_total_nao_esta_limitada_a_pagina(self):
        self.assertEqual(len(self.ids()), 205)
        self.assertEqual(len(self.ids(page=3)), 205)
        self.assertEqual(self.get(q='sem-resultados-xyz')['total_filtrado'], 0)

    def test_contas_administrativas_use_their_own_queryset(self):
        self.users[0].groups.add(Group.objects.create(name='ADMIN Administradores'))
        for view, expected in [
            (views.admin_pessoas_vinculadas_lista_ca, {self.pessoas[205].pk}),
        ]:
            with self.subTest(view=view.__name__), patch.object(views, 'render') as render:
                request = self.factory.get('/lista/')
                request.user = self.users[0]
                view.__wrapped__.__wrapped__(request)
                context = render.call_args.args[2]
                self.assertEqual(set(context['pessoas_vinculadas'].values_list('pk', flat=True)), expected)

    def test_normal_list_has_all_eligible_people_without_selection_or_global_filters(self):
        colaborador = SituacoesAtuais.objects.create(situacao_atual='Colaborador')
        excluida = SituacoesAtuais.objects.create(situacao_atual='Adido Permanente')
        PessoaVinculadaIdentificacao.objects.filter(user=self.users[0]).update(situacao_atual=colaborador)
        PessoaVinculadaIdentificacao.objects.filter(user=self.users[1]).update(situacao_atual=excluida)
        PessoaVinculadaIdentificacao.objects.filter(user=self.users[2]).update(situacao_atual=None)
        view = views.admin_pessoas_vinculadas_lista.__wrapped__.__wrapped__
        request = self.factory.get('/lista/', {'page': 2, 'situacoes': excluida.pk, 'sem_subunidade': '1'}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        dados = json.loads(view(request).content)
        self.assertEqual(dados['total_filtrado'], 203)
        self.assertEqual(dados['html'].count('data-pv-row="1"'), 203)
        self.assertNotIn('pv-selecionar-pessoa', dados['html'])
        self.assertIn('Permissões', dados['html'])
        self.assertIn('pv-celula-identificacao', dados['html'])
        request = self.factory.get('/lista/', {'q': 'ajax_200'}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(json.loads(view(request).content)['total_filtrado'], 1)

    def test_normal_list_sorts_by_situation_then_seniority_or_rank(self):
        colaborador = SituacoesAtuais.objects.create(situacao_atual='Colaborador')
        geral = SituacoesGerais.objects.create(situacao_geral='Militar')
        primeiro = PostosCategoriasCivis.objects.create(situacao_geral=geral, abreviatura='P1', ordem=1)
        segundo = PostosCategoriasCivis.objects.create(situacao_geral=geral, abreviatura='P2', ordem=2)
        casos = [
            (self.ativo, 10, primeiro), (self.ativo, 2, segundo), (self.ativo, None, primeiro),
            (self.adido, 1, segundo), (self.adido, 999, primeiro),
            (colaborador, 1, segundo), (colaborador, 999, primeiro),
        ]
        for i, (situacao, codigo, posto) in enumerate(casos):
            PessoaVinculada.objects.filter(pk=self.pessoas[i].pk).update(nome=f'Ordemteste {i}')
            PessoaVinculadaIdentificacao.objects.filter(user=self.users[i]).update(
                situacao_atual=situacao, codigo_antiguidade_relativa=codigo, posto_categoria_civil=posto,
            )
        view = views.admin_pessoas_vinculadas_lista.__wrapped__.__wrapped__
        for ordem in ('asc', 'desc', ''):
            request = self.factory.get('/lista/', {'q': 'Ordemteste', 'ordem_antiguidade': ordem}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
            html = json.loads(view(request).content)['html']
            nomes = re.findall(r'pv-celula-identificacao">[^<]*Ordemteste (\d)', html)
            self.assertEqual(nomes, ['1', '0', '2', '4', '3', '6', '5'])
        self.assertEqual(self.get(page='invalida')['pagina'], 1)
        self.assertEqual(self.get(page=9999)['pagina'], 3)

    def test_ordenacao_antiguidade_numerica_e_sem_codigo_no_fim(self):
        for i, codigo in [(0, '10.001'), (1, '2.001'), (2, '0.000'), (3, '2.001')]:
            PessoaVinculadaIdentificacao.objects.filter(user=self.users[i]).update(codigo_antiguidade_relativa=codigo)
        def ids_pagina(dados):
            return [int(valor) for valor in re.findall(r'class="pv-selecionar-pessoa" type="checkbox" value="(\d+)"', dados['html'])]
        asc = self.get(ordem_antiguidade='asc')
        desc = self.get(ordem_antiguidade='desc')
        self.assertEqual(asc['ordem_antiguidade'], 'asc')
        self.assertEqual(ids_pagina(asc)[:4], [self.pessoas[i].pk for i in [2, 1, 3, 0]])
        self.assertEqual(ids_pagina(desc)[:4], [self.pessoas[i].pk for i in [0, 1, 3, 2]])
        segunda = self.get(ordem_antiguidade='desc', page=2)
        self.assertFalse(set(ids_pagina(desc)) & set(ids_pagina(segunda)))
        filtrado = self.get(ordem_antiguidade='desc', situacoes=[self.ativo.pk])
        self.assertEqual(ids_pagina(filtrado)[:2], [self.pessoas[i].pk for i in [1, 3]])
        self.assertEqual(self.get(ordem_antiguidade='invalido')['ordem_antiguidade'], '')

    def test_primeiro_carregamento_so_disponibiliza_cem_linhas(self):
        with patch.object(views, 'render', side_effect=lambda request, template, context: context):
            context = self.view(self.factory.get('/lista/'))
        self.assertEqual(len(context['pessoas_vinculadas']), 100)
        self.assertEqual(context['total_filtrado'], 205)
        self.assertEqual(set(context['situacoes_filtro']), {self.ativo, self.adido})

    def test_edicao_massa_abrange_ids_de_paginas_diferentes(self):
        ids = [self.pessoas[1].pk, self.pessoas[201].pk]
        request = self.factory.post('/massa/', {
            'pessoas_json': json.dumps(ids), 'acao_subunidade': 'limpar',
        })
        response = views.admin_pessoas_vinculadas_data_subunidade_massa.__wrapped__.__wrapped__(request)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(json.loads(response.content)['total'], 2)
        for user in [self.users[1], self.users[201]]:
            colocacao = PessoaVinculadaColocacaoGeral.objects.get(user=user)
            self.assertIsNone(colocacao.data_colocacao_subunidade)
            self.assertEqual(colocacao.data_colocacao_btm, date(2020, 2, 3))
            self.assertEqual(colocacao.data_colocacao_unidade_estabelecimento_orgao, date(2019, 4, 5))

    def test_selecao_compacta_nao_excede_limite_de_campos_post(self):
        request = self.factory.post('/massa/', {'pessoas_json': json.dumps(list(range(6000)))})
        self.assertEqual(len(views._ids_pessoas_massa(request)), 6000)
        request = self.factory.post('/massa/', {'pessoas_json': '{invalido'})
        response = views.admin_pessoas_vinculadas_subunidade_massa.__wrapped__.__wrapped__(request)
        self.assertEqual(response.status_code, 400)

    def test_antiguidade_massa_preserva_outros_campos_e_pesquisa_codigo(self):
        method = views.admin_pessoas_vinculadas_antiguidade_massa.__wrapped__.__wrapped__
        ids = [self.pessoas[1].pk, self.pessoas[201].pk]
        response = method(self.factory.post('/massa/', {
            'pessoas_json': json.dumps(ids), 'codigo_antiguidade_relativa': '123,456',
        }))
        self.assertEqual(response.status_code, 200, response.content)
        self.assertEqual(json.loads(response.content)['total'], 2)
        for user in [self.users[1], self.users[201]]:
            identificacao = PessoaVinculadaIdentificacao.objects.get(user=user)
            self.assertEqual(identificacao.codigo_antiguidade_relativa, Decimal('123.456'))
            self.assertEqual(identificacao.situacao_atual_id, self.ativo.pk)
            self.assertEqual(identificacao.data_inicio_situacao, date(2020, 1, 1))
        self.assertEqual(self.ids(q='123,456'), set(ids))
        self.assertEqual(self.ids(q='123.456'), set(ids))
        self.assertIn('123,456', self.get(q='ajax_201')['html'])

    def test_antiguidade_massa_valida_precisao_vazio_e_contas_administrativas(self):
        method = views.admin_pessoas_vinculadas_antiguidade_massa.__wrapped__.__wrapped__
        for codigo in ['', 'invalido', '1234.567', '1.2345']:
            with self.subTest(codigo=codigo):
                response = method(self.factory.post('/massa/', {
                    'pessoas': [self.pessoas[1].pk], 'codigo_antiguidade_relativa': codigo,
                }))
                self.assertEqual(response.status_code, 400)
        response = method(self.factory.post('/massa/', {
            'pessoas': [self.pessoas[1].pk, self.pessoas[205].pk], 'codigo_antiguidade_relativa': '0.000',
        }))
        self.assertEqual(response.status_code, 400)
        self.assertIsNone(PessoaVinculadaIdentificacao.objects.get(user=self.users[1]).codigo_antiguidade_relativa)
        response = method(self.factory.post('/massa/', {
            'pessoas': [self.pessoas[1].pk], 'codigo_antiguidade_relativa': '0.000',
        }))
        self.assertEqual(response.status_code, 200, response.content)
        self.assertIn('0,000', self.get(q='ajax_001')['html'])

    def test_lista_e_selecao_exigem_autenticacao(self):
        request = self.factory.get('/lista/', {'selecionar_todos': '1'})
        request.user = AnonymousUser()
        self.assertEqual(views.admin_pessoas_vinculadas_lista_global(request).status_code, 302)


class ListaGlobalEdicaoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user, cls.outro = User.objects.bulk_create([User(username='edicao_ajax'), User(username='outro_ajax')])
        # Deliberately different PKs: URL identifies PessoaVinculada, not User.
        cls.pessoa = PessoaVinculada.objects.create(pk=90001, user=cls.user, nome='Militar de Teste')
        cls.admin = PessoaVinculada.objects.create(pk=90002, user=cls.outro, nome='Conta Administrativa', conta_administrativa=True)
        cls.geral = SituacoesGerais.objects.create(situacao_geral='Militar')
        cls.civil = SituacoesGerais.objects.create(situacao_geral='Civil')
        cls.ativo = SituacoesAtuais.objects.create(situacao_atual='Ativo')
        cls.posto = PostosCategoriasCivis.objects.create(situacao_geral=cls.geral, abreviatura='SCh', extenso='Sargento-chefe')
        cls.posto_civil = PostosCategoriasCivis.objects.create(situacao_geral=cls.civil, abreviatura='AssTec', extenso='Assistente Técnico')
        cls.categoria = CategoriasMilitares.objects.create(extenso='Sargento')
        cls.categoria.postos_categorias_civis.add(cls.posto)
        cls.forma = FormasPrestacaoServico.objects.create(abreviatura='QP', extenso='Quadro Permanente')
        cls.forma.postos_categorias_civis.add(cls.posto)
        cls.identificacao = PessoaVinculadaIdentificacao.objects.create(
            user=cls.user, situacao_geral=cls.geral, situacao_atual=cls.ativo,
            posto_categoria_civil=cls.posto, forma_prestacao_servico=cls.forma,
            categoria_militar=cls.categoria, codigo_antiguidade_relativa='1.001',
        )
        cls.unidade = UnidadesEstabelecimentosOrgaos.objects.create(extenso='Unidade de Teste')
        cls.outra_unidade = UnidadesEstabelecimentosOrgaos.objects.create(extenso='Outra Unidade')
        cls.subunidade = Subunidades.objects.create(unidade_estabelecimento_orgao=cls.unidade, abreviatura='CCS', abreviatura_interna='CCS')
        cls.outra_subunidade = Subunidades.objects.create(unidade_estabelecimento_orgao=cls.outra_unidade, abreviatura='Outra')
        cls.colocacao = PessoaVinculadaColocacaoGeral.objects.create(user=cls.user, unidade_estabelecimento_orgao=cls.unidade, subunidade=cls.subunidade)

    def setUp(self):
        self.factory = RequestFactory()
        self.view = views.admin_pessoas_vinculadas_editar_modal.__wrapped__.__wrapped__

    def request(self, tipo, data=None, method='get', pk=None):
        pk = self.pessoa.pk if pk is None else pk
        url = reverse('admin_pessoas_vinculadas_editar_modal', args=[pk, tipo])
        request = getattr(self.factory, method)(url, data or {})
        request.user = self.user
        return self.view(request, pk, tipo)

    def identificacao_data(self, **alteracoes):
        data = {
            'situacao_geral': self.geral.pk, 'situacao_atual': self.ativo.pk,
            'posto_categoria_civil': self.posto.pk, 'categoria_militar': self.categoria.pk,
            'forma_prestacao_servico': self.forma.pk, 'codigo_antiguidade_relativa': '1.001',
            'data_inicio_situacao': '2026-10-01', 'em_formacao': 'on', 'observacoes': 'Curso de teste',
        }
        data.update(alteracoes)
        return {'pv-edicao-' + nome: valor for nome, valor in data.items()}

    def test_modais_com_secoes_datas_nativas_e_sem_campo_user(self):
        for tipo in ['identificacao', 'colocacao']:
            response = self.request(tipo)
            self.assertEqual(response.status_code, 200)
            html = json.loads(response.content)['html']
            self.assertIn('pv-ed-section', html)
            self.assertIn('type="date"', html)
            self.assertIn('csrfmiddlewaretoken', html)
            self.assertNotIn('name="pv-edicao-user"', html)
            self.assertIn('data-pv-chain-parent', html)

    def test_gravar_identificacao_por_user_correto_e_atualizar_tabela(self):
        response = self.request('identificacao', self.identificacao_data(**{'user': self.outro.pk}), 'post')
        self.assertEqual(response.status_code, 200, response.content)
        self.identificacao.refresh_from_db()
        self.assertEqual(self.identificacao.user_id, self.user.pk)
        self.assertTrue(self.identificacao.em_formacao)
        self.assertEqual(self.identificacao.observacoes, 'Curso de teste')
        self.assertEqual(self.identificacao.data_inicio_situacao, date(2026, 10, 1))
        self.assertEqual(json.loads(response.content)['situacao_id'], self.ativo.pk)
        response = views.admin_pessoas_vinculadas_lista_global.__wrapped__.__wrapped__(
            self.factory.get('/lista/', {'q': self.user.username}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        )
        html = json.loads(response.content)['html']
        self.assertIn('title="Curso de teste"', html)
        self.assertIn('01/10/2026', html)
        self.assertIn('data-pv-editar-url', html)

    def test_chain_filtra_e_auto_seleciona_somente_opcoes_validas(self):
        response = self.request('identificacao', {'dependencias': '1', 'pv-edicao-situacao_geral': self.geral.pk})
        campos = json.loads(response.content)['campos']
        self.assertEqual(campos['pv-edicao-posto_categoria_civil']['value'], str(self.posto.pk))
        self.assertEqual(campos['pv-edicao-categoria_militar']['value'], str(self.categoria.pk))
        self.assertEqual(campos['pv-edicao-forma_prestacao_servico']['value'], str(self.forma.pk))
        response = self.request('identificacao', {'dependencias': '1', 'pv-edicao-situacao_geral': self.civil.pk})
        campos = json.loads(response.content)['campos']
        self.assertEqual(campos['pv-edicao-posto_categoria_civil']['value'], str(self.posto_civil.pk))
        self.assertEqual(campos['pv-edicao-categoria_militar']['options'], [])
        response = self.request('identificacao', self.identificacao_data(posto_categoria_civil=self.posto_civil.pk), 'post')
        self.assertEqual(response.status_code, 422)
        self.identificacao.refresh_from_db()
        self.assertEqual(self.identificacao.posto_categoria_civil_id, self.posto.pk)

    def test_validacao_modelo_e_valores_preenchidos_sao_preservados(self):
        response = self.request('colocacao', {
            'pv-edicao-unidade_estabelecimento_orgao': self.unidade.pk,
            'pv-edicao-subunidade': self.subunidade.pk,
            'pv-edicao-cenge': 'on', 'pv-edicao-data_colocacao_subunidade': '2026-10-02',
        }, 'post')
        self.assertEqual(response.status_code, 422)
        html = json.loads(response.content)['html']
        self.assertIn('Não Orgânico', html)
        self.assertIn('2026-10-02', html)
        self.colocacao.refresh_from_db()
        self.assertFalse(self.colocacao.cenge)

    def test_colocacao_filtra_subunidades_e_grava(self):
        response = self.request('colocacao', {'dependencias': '1', 'pv-edicao-unidade_estabelecimento_orgao': self.unidade.pk})
        options = json.loads(response.content)['campos']['pv-edicao-subunidade']['options']
        self.assertEqual([opcao['value'] for opcao in options], [str(self.subunidade.pk)])
        data = {
            'pv-edicao-unidade_estabelecimento_orgao': self.unidade.pk,
            'pv-edicao-subunidade': self.outra_subunidade.pk,
            'pv-edicao-data_colocacao_subunidade': '2026-10-03',
            'pv-edicao-ordem_servico_colocacao_subunidade': '123',
        }
        self.assertEqual(self.request('colocacao', data, 'post').status_code, 422)
        data['pv-edicao-subunidade'] = self.subunidade.pk
        response = self.request('colocacao', data, 'post')
        self.assertEqual(response.status_code, 200, response.content)
        self.colocacao.refresh_from_db()
        self.assertEqual(self.colocacao.data_colocacao_subunidade, date(2026, 10, 3))
        self.assertEqual(self.colocacao.ordem_servico_colocacao_subunidade, '123')

    def test_contas_administrativas_e_tipos_invalidos_sao_recusados(self):
        with self.assertRaises(Http404):
            self.request('identificacao', pk=self.admin.pk)
        with self.assertRaises(Http404):
            self.request('outro')
        request = self.factory.get('/modal/')
        request.user = AnonymousUser()
        self.assertEqual(views.admin_pessoas_vinculadas_editar_modal(request, self.pessoa.pk, 'identificacao').status_code, 302)

    def test_colocacao_qp_e_nao_qp_so_apresentam_o_grupo_aplicavel(self):
        from modulos.administracao.forms_lista_global import ColocacaoListaGlobalForm
        form = ColocacaoListaGlobalForm(instance=self.colocacao)
        secoes = form.secoes()
        self.assertEqual([secao['titulo'] for secao in secoes], ['Unidade', 'Subunidade', 'Enquadramento orgânico', 'Batalhão', 'GMP'])
        self.assertEqual([campo.name for campo in secoes[-1]['campos']], ['gmp'])
        self.assertTrue(form.fields['agps'].disabled)
        PessoaVinculadaIdentificacao.objects.filter(pk=self.identificacao.pk).update(forma_prestacao_servico=None)
        colocacao = PessoaVinculadaColocacaoGeral.objects.get(pk=self.colocacao.pk)
        form = ColocacaoListaGlobalForm(instance=colocacao)
        self.assertEqual(form.secoes()[-1]['titulo'], 'AGPS')
        self.assertEqual([campo.name for campo in form.secoes()[-1]['campos']], ['agps'])
        self.assertTrue(form.fields['gmp'].disabled)

    def test_regras_organicas_e_batalhao_para_todas_as_subunidades(self):
        from modulos.administracao.forms_lista_global import ColocacaoListaGlobalForm
        casos = {
            'CCS': ({'cmd_seccmd', 'cenge'}, False),
            'CompGE': ({'compge_cmd_seccmd', 'compge_pel1', 'compge_pel2', 'compge_pel3'}, False),
            'BTm/CCS': ({'cmd_seccmd'}, True),
            'BTm/CTm': (set(), True),
            'BTm/CTmAp': (set(), True),
            'Outra': (set(), False),
        }
        for abreviatura, (permitidos, batalhao) in casos.items():
            with self.subTest(abreviatura=abreviatura):
                sub = Subunidades.objects.create(unidade_estabelecimento_orgao=self.unidade, abreviatura=abreviatura)
                form = ColocacaoListaGlobalForm({
                    'pv-edicao-unidade_estabelecimento_orgao': self.unidade.pk,
                    'pv-edicao-subunidade': sub.pk,
                }, instance=self.colocacao, prefix='pv-edicao')
                disponiveis = {nome for nome in form.regras_organicas if not form.fields[nome].disabled}
                self.assertEqual(disponiveis, permitidos)
                self.assertEqual(form.fields['data_colocacao_btm'].disabled, not batalhao)
                self.assertEqual(form.secoes()[2]['oculta'], not bool(permitidos))
                self.assertEqual(form.secoes()[3]['oculta'], not batalhao)

    def test_mudar_subunidade_limpa_so_o_enquadramento_que_deixa_de_se_aplicar(self):
        PessoaVinculadaColocacaoGeral.objects.filter(pk=self.colocacao.pk).update(
            cmd_seccmd=True, cenge=True, data_colocacao_btm=date(2020, 1, 2),
        )
        compge = Subunidades.objects.create(unidade_estabelecimento_orgao=self.unidade, abreviatura='CompGE')
        response = self.request('colocacao', {
            'pv-edicao-unidade_estabelecimento_orgao': self.unidade.pk,
            'pv-edicao-subunidade': compge.pk,
            'pv-edicao-compge_pel1': 'on',
            'pv-edicao-cenge': 'on',  # Inapplicable posted values are ignored.
        }, 'post')
        self.assertEqual(response.status_code, 200, response.content)
        self.colocacao.refresh_from_db()
        self.assertFalse(self.colocacao.cmd_seccmd)
        self.assertFalse(self.colocacao.cenge)
        self.assertTrue(self.colocacao.compge_pel1)
        self.assertEqual(self.colocacao.data_colocacao_btm, date(2020, 1, 2))
