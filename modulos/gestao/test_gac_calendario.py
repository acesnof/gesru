import re
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth.models import Group, User, AnonymousUser
from django.test import TestCase, Client, RequestFactory
from django.template.loader import render_to_string
from django.utils import timezone
from django.urls import reverse

from modulos.gestao.models import GACEvento, GACCategoriaEvento
from modulos.administracao.models import SituacoesAtuais, PostosCategoriasCivis, FormasPrestacaoServico, ArmasServicos
from modulos.pessoas.vinculadas.models import PessoaVinculada
from modulos.gestao.context_processors import alertas_gac


class GACCalendarioTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        # A barra global pressupõe que os grupos do catálogo já existem.
        names = set()
        for directory in (Path(settings.BASE_DIR) / 'templates', Path(settings.BASE_DIR) / 'modulos'):
            for template in directory.rglob('*.html'):
                names.update(re.findall(r"has_group:\s*'([^']+)'", template.read_text(encoding='utf-8')))
        Group.objects.bulk_create([Group(name=name) for name in names], ignore_conflicts=True)
        cls.user = User.objects.create_user(username='gac-calendario')
        cls.user.groups.add(Group.objects.get(name='CMD Gabinete Apoio ao Comandante'))

    def setUp(self):
        self.client.force_login(self.user)
        self.url = reverse('comando_gac_eventos')
        self.data = {'titulo': 'Reunião de coordenação', 'inicio': '2026-11-19T09:00:00',
                     'fim': '2026-11-19T10:00:00', 'local': 'Sala de reuniões'}

    def test_criar_editar_reagendar_apagar(self):
        response = self.client.post(self.url, self.data)
        self.assertEqual(response.status_code, 201)
        pk = response.json()['id']
        evento = GACEvento.objects.get(pk=pk)
        self.assertEqual(evento.criado_por, self.user)
        detail = reverse('comando_gac_evento', args=[pk])
        self.assertEqual(self.client.post(detail, {**self.data, 'inicio': '2026-11-20T14:00', 'fim': '2026-11-20T16:00'}).status_code, 200)
        self.assertEqual(self.client.post(detail, {'acao': 'apagar'}).status_code, 200)
        self.assertFalse(GACEvento.objects.filter(pk=pk).exists())

    def test_multiplos_dias_fim_exclusivo_e_sobreposicao(self):
        response = self.client.post(self.url, {**self.data, 'inicio': '2026-11-18T00:00', 'fim': '2026-11-22T00:00', 'dia_inteiro': 'on'})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()['end'], '2026-11-22')
        self.assertTrue(response.json()['allDay'])
        found = self.client.get(self.url, {'start': '2026-11-20T00:00', 'end': '2026-11-21T00:00'}).json()
        self.assertEqual(len(found), 1)
        self.assertEqual(self.client.get(self.url, {'start': '2026-11-22T00:00', 'end': '2026-11-23T00:00'}).json(), [])

    def test_rejeita_intervalos_invalidos_e_horas_em_dia_inteiro(self):
        for data in ({'fim': self.data['inicio']}, {'fim': '2026-11-18T10:00'}, {'dia_inteiro': 'on'}, {'titulo': ' '}):
            self.assertEqual(self.client.post(self.url, {**self.data, **data}).status_code, 400)
        self.assertFalse(GACEvento.objects.exists())
        for query in ({}, {'start': 'abc', 'end': '2026-11-20'}, {'start': '2026-11-21', 'end': '2026-11-20'}):
            self.assertEqual(self.client.get(self.url, query).status_code, 400)

    def test_horario_verao_e_transicao_dia_inteiro(self):
        response = self.client.post(self.url, {**self.data, 'inicio': '2026-07-15T09:00', 'fim': '2026-07-15T10:00'})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()['start'], '2026-07-15T09:00:00+01:00')
        response = self.client.post(self.url, {**self.data, 'inicio': '2026-03-28T00:00', 'fim': '2026-03-31T00:00', 'dia_inteiro': 'on'})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()['start'], '2026-03-28')
        self.assertEqual(response.json()['end'], '2026-03-31')
        self.assertEqual(self.client.post(self.url, {**self.data, 'inicio': '2026-03-29T01:30', 'fim': '2026-03-29T03:00'}).status_code, 400)

    def test_categorias_cores_e_eliminacao_preserva_evento(self):
        url = reverse('comando_gac_categorias')
        created = self.client.post(url, {'nome': 'Cerimónias', 'cor': '#123abc'})
        self.assertEqual(created.status_code, 200)
        pk = created.json()['id']
        self.assertEqual(self.client.post(url, {'nome': 'cerimónias', 'cor': '#123abc'}).status_code, 400)
        self.assertEqual(self.client.post(url, {'nome': 'Outra', 'cor': 'red;script'}).status_code, 400)
        self.client.post(self.url, {**self.data, 'categoria': pk})
        self.assertEqual(self.client.post(url, {'id': pk, 'acao': 'apagar'}).status_code, 200)
        self.assertIsNone(GACEvento.objects.get().categoria_id)
        self.assertFalse(GACCategoriaEvento.objects.exists())

    def test_pesquisa_e_metodos(self):
        self.client.post(self.url, self.data)
        period = {'start': '2026-11-01', 'end': '2026-12-01'}
        self.assertEqual(len(self.client.get(self.url, {**period, 'q': 'coordenação'}).json()), 1)
        self.assertEqual(self.client.get(self.url, {**period, 'q': 'inexistente'}).json(), [])
        self.assertEqual(self.client.get(reverse('comando_gac_evento', args=[GACEvento.objects.get().pk])).status_code, 405)

    def test_acesso_autenticacao_e_csrf(self):
        anonymous = Client()
        self.assertEqual(anonymous.get(self.url).status_code, 401)
        other = User.objects.create_user(username='sem-acesso-gac')
        self.client.force_login(other)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertEqual(self.client.post(reverse('comando_gac_categorias'), {'nome': 'X', 'cor': '#123456'}).status_code, 403)
        protected = Client(enforce_csrf_checks=True)
        protected.force_login(self.user)
        self.assertEqual(protected.post(self.url, self.data).status_code, 403)

    def test_dashboard_integra_barra_global_e_aba(self):
        response = self.client.get(reverse('comando_gac_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'barra_lateral/barra_lateral.html')
        self.assertContains(response, 'gac-area-calendar')
        self.assertContains(response, 'gac-calendar')

    def categoria_convite(self):
        return GACCategoriaEvento.objects.create(nome='Convites externos', cor='#446688', cerimonia_externa_comandante=True)

    def test_eventos_passados_mantem_cores_e_classe_opacidade_independente_de_pendencias(self):
        from modulos.gestao.v_views.views_comando_gab_apoio_cmdt import _evento_json
        categoria = self.categoria_convite()
        agora = timezone.now()
        cores = []
        for pendente in (False, True):
            evento = GACEvento.objects.create(titulo='Passado', categoria=categoria,
                                              inicio=agora - timedelta(hours=2), fim=agora,
                                              tem_guia_marcha=pendente, convite_entidade_respondida=not pendente)
            with patch('django.utils.timezone.now', return_value=agora):
                data = _evento_json(evento)
                self.assertEqual(self.contexto_alertas()['total'], 0)
            self.assertTrue(data['extendedProps']['passado'])
            self.assertIn('gac-event-past', data['classNames'])
            self.assertEqual(data['borderColor'], categoria.cor)
            self.assertEqual(data['backgroundColor'], categoria.cor)
            self.assertNotIn('textColor', data)
            self.assertEqual(data['extendedProps']['guia_marcha_pendente'], pendente)
            cores.append(data['backgroundColor'])
        self.assertEqual(cores[0], cores[1])

    def test_evento_em_curso_mantem_cor_e_alertas_ate_terminar(self):
        from modulos.gestao.v_views.views_comando_gab_apoio_cmdt import _evento_json
        categoria = self.categoria_convite()
        agora = timezone.now()
        evento = GACEvento.objects.create(titulo='Em curso', categoria=categoria, tem_guia_marcha=True,
                                          inicio=agora - timedelta(hours=1), fim=agora + timedelta(hours=1))
        with patch('django.utils.timezone.now', return_value=agora):
            data = _evento_json(evento)
            self.assertFalse(data['extendedProps']['passado'])
            self.assertEqual(data['backgroundColor'], categoria.cor)
            self.assertEqual(self.contexto_alertas()['total'], 2)
        with patch('django.utils.timezone.now', return_value=evento.fim):
            self.assertTrue(_evento_json(evento)['extendedProps']['passado'])
            self.assertEqual(self.contexto_alertas()['total'], 0)

    def test_via_rececao_opcional_e_campos_condicionais(self):
        categoria = self.categoria_convite()
        for via in ('', 'email', 'gesdoc', 'verbal', 'outro'):
            response = self.client.post(self.url, {**self.data, 'categoria': categoria.pk, 'convite_via_rececao': via})
            self.assertEqual(response.status_code, 201)
            self.assertEqual(response.json()['extendedProps']['convite_via_rececao'], via)
        response = self.client.post(self.url, {**self.data, 'categoria': categoria.pk,
                                               'convite_via_rececao': 'gesdoc', 'convite_gesdoc': 'ENT-123'})
        pk = response.json()['id']
        self.assertEqual(response.json()['extendedProps']['convite_gesdoc'], 'ENT-123')
        url = reverse('comando_gac_evento', args=[pk])
        response = self.client.post(url, {**self.data, 'categoria': categoria.pk, 'convite_via_rececao': 'outro',
                                         'convite_gesdoc': 'ENT-123', 'convite_rececao_observacoes': 'Recebido por correio'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['extendedProps']['convite_gesdoc'], '')
        self.assertEqual(response.json()['extendedProps']['convite_rececao_observacoes'], 'Recebido por correio')
        response = self.client.post(url, {'acao': 'reagendar', 'inicio': '2026-11-21T09:00', 'fim': '2026-11-21T10:00'})
        self.assertEqual(response.json()['extendedProps']['convite_rececao_observacoes'], 'Recebido por correio')
        self.assertEqual(self.client.post(self.url, {**self.data, 'categoria': categoria.pk, 'convite_via_rececao': 'invalida'}).status_code, 400)

    def test_data_envio_resposta_obrigatoria_editavel_e_limpa_ao_reabrir(self):
        categoria = self.categoria_convite()
        data = {**self.data, 'categoria': categoria.pk, 'convite_recebido': 'on', 'convite_encaminhado': 'on',
                'convite_resposta_recebida': 'on', 'convite_decisao': 'participa', 'convite_entidade_respondida': 'on'}
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 400)
        self.assertIn('convite_data_envio_resposta', response.json()['erros'])
        response = self.client.post(self.url, {**data, 'convite_data_envio_resposta': '2026-11-15'})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()['extendedProps']['convite_data_envio_resposta'], '2026-11-15')
        url = reverse('comando_gac_evento', args=[response.json()['id']])
        response = self.client.post(url, {'acao': 'reagendar', 'inicio': '2026-11-21T09:00', 'fim': '2026-11-21T10:00'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['extendedProps']['convite_data_envio_resposta'], '2026-11-15')
        data.pop('convite_entidade_respondida')
        response = self.client.post(url, {**data, 'convite_data_envio_resposta': '2026-11-15'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['extendedProps']['convite_data_envio_resposta'], '')

    def test_guardar_quarta_etapa_num_evento_existente(self):
        categoria = self.categoria_convite()
        data = {**self.data, 'categoria': categoria.pk, 'convite_recebido': 'on', 'convite_encaminhado': 'on',
                'convite_resposta_recebida': 'on', 'convite_decisao': 'participa'}
        created = self.client.post(self.url, data)
        pk = created.json()['id']
        response = self.client.post(reverse('comando_gac_evento', args=[pk]),
                                    {**data, 'convite_entidade_respondida': 'on', 'convite_data_envio_resposta': '2026-11-20'})
        self.assertEqual(response.status_code, 200)
        evento = GACEvento.objects.get(pk=pk)
        self.assertTrue(evento.convite_entidade_respondida)
        self.assertEqual(str(evento.convite_data_envio_resposta), '2026-11-20')

    def contexto_alertas(self, user=None):
        request = RequestFactory().get('/')
        request.user = self.user if user is None else user
        return alertas_gac(request)['gac_alertas']

    def evento_futuro_alertas(self, **kwargs):
        agora = timezone.now()
        return GACEvento.objects.create(titulo='Evento futuro', inicio=agora + timedelta(days=5),
                                         fim=agora + timedelta(days=5, hours=1), **kwargs)

    def test_alertas_gac_apenas_grupos_autorizados(self):
        self.evento_futuro_alertas(tem_guia_marcha=True)
        with self.assertNumQueries(0):
            contexto = self.contexto_alertas(AnonymousUser())
        self.assertFalse(contexto['autorizado'])
        outro = User.objects.create_user(username='sem-grupo-alertas')
        with self.assertNumQueries(1):
            contexto = self.contexto_alertas(outro)
        self.assertEqual(contexto['total'], 0)
        partial = 'gestao/comando/gabinete_apoio_comandante/includes/alertas_cabecalho.html'
        self.assertNotIn('gac-header-alerts', render_to_string(partial, {'gac_alertas': contexto}))
        outro.groups.add(Group.objects.get(name='ADMIN Administradores'))
        self.assertEqual(self.contexto_alertas(outro)['total'], 1)
        self.assertEqual(self.contexto_alertas()['total'], 1)

    def test_alertas_gac_conta_pendencias_exclui_cancelados_passados_e_resolvidos(self):
        categoria = self.categoria_convite()
        evento = self.evento_futuro_alertas(categoria=categoria, tem_guia_marcha=True,
                                           convite_limite_resposta=timezone.localdate() - timedelta(days=1))
        self.evento_futuro_alertas(categoria=categoria, tem_guia_marcha=True, cancelado=True)
        self.evento_futuro_alertas(categoria=categoria, tem_guia_marcha=True, guia_marcha_pedida=True, convite_entidade_respondida=True)
        GACEvento.objects.create(titulo='Passado', inicio=timezone.now() - timedelta(days=2),
                                 fim=timezone.now() - timedelta(days=1), categoria=categoria, tem_guia_marcha=True)
        contexto = self.contexto_alertas()
        self.assertEqual((contexto['total'], contexto['guias'], contexto['respostas']), (2, 1, 1))
        self.assertEqual(len(contexto['itens']), 2)
        self.assertTrue(all(item['categoria'] == categoria.nome for item in contexto['itens']))
        self.assertEqual([item['grupo'] for item in contexto['itens']], ['Guias de Marcha', 'Respostas a convites'])
        self.assertTrue(any(item['atrasado'] for item in contexto['itens']))
        self.assertTrue(all(f'?evento={evento.pk}' in item['url'] for item in contexto['itens']))
        html = render_to_string('gestao/comando/gabinete_apoio_comandante/includes/alertas_cabecalho.html', {'gac_alertas': contexto})
        self.assertIn('gac-header-alerts', html)
        self.assertIn('Guia de Marcha por pedir', html)
        self.assertIn('Resposta à entidade pendente', html)
        self.assertIn(categoria.nome, html)
        self.assertIn('Respostas a convites', html)
        GACEvento.objects.filter(pk=evento.pk).update(guia_marcha_pedida=True, convite_entidade_respondida=True)
        self.assertEqual(self.contexto_alertas()['total'], 0)

    def test_alertas_gac_mostra_lista_completa(self):
        for i in range(7):
            self.evento_futuro_alertas(tem_guia_marcha=True)
        contexto = self.contexto_alertas()
        self.assertEqual(contexto['total'], 7)
        self.assertEqual(len(contexto['itens']), 7)

    def test_alertas_ajax_reflete_gravacao_e_fica_vazio_sem_pendencias(self):
        categoria = self.categoria_convite()
        evento = self.evento_futuro_alertas(categoria=categoria, tem_guia_marcha=True)
        endpoint = reverse('comando_gac_alertas')
        response = self.client.get(endpoint)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['total'], 2)
        self.assertIn('gac-header-alerts', response.json()['html'])
        self.assertIn('no-store', response['Cache-Control'])
        data = {'titulo': evento.titulo, 'inicio': evento.inicio.isoformat(), 'fim': evento.fim.isoformat(),
                'categoria': categoria.pk, 'tem_guia_marcha': 'on', 'guia_marcha_pedida': 'on',
                'guia_marcha_data_pedido': str(timezone.localdate()), 'convite_recebido': 'on',
                'convite_encaminhado': 'on', 'convite_resposta_recebida': 'on', 'convite_decisao': 'participa',
                'convite_entidade_respondida': 'on', 'convite_data_envio_resposta': str(timezone.localdate())}
        self.assertEqual(self.client.post(reverse('comando_gac_evento', args=[evento.pk]), data).status_code, 200)
        response = self.client.get(endpoint)
        self.assertEqual(response.json()['total'], 0)
        self.assertEqual(response.json()['html'].strip(), '')
        data['guia_marcha_pedida'] = ''
        self.assertEqual(self.client.post(reverse('comando_gac_evento', args=[evento.pk]), data).status_code, 200)
        response = self.client.get(endpoint)
        self.assertEqual(response.json()['total'], 1)
        self.assertIn('Guia de Marcha por pedir', response.json()['html'])

    def test_alertas_ajax_exige_permissoes_e_apenas_leitura(self):
        url = reverse('comando_gac_alertas')
        self.assertEqual(Client().get(url).status_code, 401)
        self.assertEqual(self.client.post(url).status_code, 405)
        user = User.objects.create_user(username='sem-permissao-alertas-ajax')
        self.client.force_login(user)
        self.assertEqual(self.client.get(url).status_code, 403)

    def test_ligacao_alerta_abre_evento_indicado(self):
        evento = self.evento_futuro_alertas(tem_guia_marcha=True)
        response = self.client.get(reverse('comando_gac_dashboard'), {'evento': evento.pk})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['gac_evento_inicial']['id'], str(evento.pk))
        self.assertContains(response, 'gac-evento-inicial')
        response = self.client.get(reverse('comando_gac_dashboard'), {'evento': 'abc'})
        self.assertIsNone(response.context['gac_evento_inicial'])

    def pessoa_resposta(self, nim, nome, apelido, posto, abreviatura, antiguidade):
        pessoa = self.pessoa(nim, 'Ativo')
        pessoa.nome, pessoa.apelido_em_uso = nome, apelido
        pessoa.save()
        identificacao = pessoa.user.pessoa_vinculada_identificacao
        identificacao.posto_categoria_civil = PostosCategoriasCivis.objects.create(extenso=posto, abreviatura=abreviatura)
        identificacao.forma_prestacao_servico = FormasPrestacaoServico.objects.create(abreviatura='QP')
        identificacao.codigo_antiguidade_relativa = antiguidade
        identificacao.save()
        carreira = pessoa.user.pessoa_vinculada_carreira_qualificacao
        carreira.arma_servico = ArmasServicos.objects.create(abreviatura='Tm')
        carreira.save()
        return pessoa

    def test_respostas_modelo_tres_decisoes_antiguidade_e_sem_gravacao(self):
        comandante = self.pessoa_resposta('10000001', 'Fernando António Antunes da Silva', 'Silva', 'Coronel', 'Cor', 1)
        junior = self.pessoa_resposta('10000002', 'João Miguel Costa', 'Costa', 'Capitão', 'Cap', 30)
        senior = self.pessoa_resposta('10000003', 'Jorge Manuel Pimenta', 'Pimenta', 'Major', 'Maj', 10)
        categoria = self.categoria_convite()
        categoria.comandante = comandante
        categoria.save()
        data = {**self.data, 'acao': 'resposta_modelo', 'categoria': categoria.pk, 'convite_recebido': 'on',
                'convite_encaminhado': 'on', 'convite_resposta_recebida': 'on',
                'participantes': [junior.pk, comandante.pk, senior.pk]}
        for decisao in ('participa', 'nao_participa', 'representante'):
            response = self.client.post(self.url, {**data, 'convite_decisao': decisao})
            self.assertEqual(response.status_code, 200)
            texto = response.json()['texto']
            self.assertIn('Coronel Tm Fernando António Antunes da Silva', texto)
            self.assertIn(self.data['titulo'], texto)
            if decisao == 'representante':
                self.assertIn('representado pelo Major Tm Jorge Manuel Pimenta', texto)
                self.assertIn('fazendo-se acompanhar pelo Capitão Tm João Miguel Costa', texto)
                self.assertIn('por motivos de agenda', texto)
            elif decisao == 'participa':
                self.assertIn('confirmar a sua presença', texto)
                self.assertIn('Major Tm Jorge Manuel Pimenta e pelo Capitão Tm João Miguel Costa', texto)
                self.assertNotIn('por motivos de agenda', texto)
            else:
                self.assertIn('por motivos de agenda', texto)
                self.assertNotIn('fazendo-se acompanhar', texto)
            self.assertFalse(GACEvento.objects.exists())

    def test_resposta_modelo_valida_comandante_decisao_e_representante(self):
        categoria = self.categoria_convite()
        data = {**self.data, 'acao': 'resposta_modelo', 'categoria': categoria.pk,
                'convite_recebido': 'on', 'convite_encaminhado': 'on', 'convite_resposta_recebida': 'on',
                'convite_decisao': 'representante'}
        self.assertEqual(self.client.post(self.url, data).status_code, 400)
        categoria.comandante = self.pessoa_resposta('10000001', 'Fernando António Silva', 'Silva', 'Coronel', 'Cor', 1)
        categoria.save()
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 400)
        self.assertIn('Participantes', response.json()['erro'])
        self.assertFalse(GACEvento.objects.exists())

    def test_categoria_associa_comandante_ativo(self):
        pessoa = self.pessoa('comandante-ativo', 'Ativo')
        url = reverse('comando_gac_categorias')
        response = self.client.post(url, {'nome': 'Convites do Comandante', 'cor': '#446688',
                                         'cerimonia_externa_comandante': 'on', 'comandante': pessoa.pk})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['comandante']['id'], pessoa.pk)
        self.assertEqual(self.client.get(url).json()[0]['comandante']['id'], pessoa.pk)
        inativo = self.pessoa('comandante-inativo', 'Inativo')
        self.assertEqual(self.client.post(url, {'nome': 'Outra', 'cor': '#446688', 'comandante': inativo.pk}).status_code, 400)

    def test_representante_identificado_nos_participantes_sem_campo_separado(self):
        categoria = self.categoria_convite()
        pessoa = self.pessoa('representante', 'Ativo')
        data = {**self.data, 'categoria': categoria.pk, 'convite_recebido': 'on', 'convite_encaminhado': 'on',
                'convite_resposta_recebida': 'on', 'convite_decisao': 'representante', 'participantes': [pessoa.pk]}
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()['extendedProps']['participantes'][0]['id'], pessoa.pk)
        self.assertFalse(response.json()['extendedProps']['cancelado'])
        url = reverse('comando_gac_evento', args=[response.json()['id']])
        response = self.client.post(url, {**data, 'convite_entidade_respondida': 'on', 'convite_data_envio_resposta': '2026-11-18'})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['extendedProps']['convite_entidade_respondida'])

    def test_prazo_no_calendario_mesmo_com_evento_fora_do_periodo(self):
        categoria = self.categoria_convite()
        response = self.client.post(self.url, {**self.data, 'categoria': categoria.pk,
                                               'inicio': '2026-12-20T09:00', 'fim': '2026-12-20T10:00',
                                               'convite_limite_resposta': '2026-11-25'})
        self.assertEqual(response.status_code, 201)
        pk = response.json()['id']
        found = self.client.get(self.url, {'start': '2026-11-01', 'end': '2026-12-01'}).json()
        self.assertEqual(len(found), 1)
        prazo = found[0]
        self.assertEqual(prazo['id'], f'resposta-{pk}')
        self.assertEqual(prazo['start'], '2026-11-25')
        self.assertEqual(prazo['end'], '2026-11-26')
        self.assertEqual(prazo['title'], 'Resposta a: ' + self.data['titulo'])
        self.assertEqual(prazo['backgroundColor'], 'transparent')
        self.assertEqual(prazo['textColor'], categoria.cor)
        self.assertFalse(prazo['editable'])
        self.assertEqual(prazo['extendedProps']['evento_origem']['id'], pk)
        self.assertEqual(self.client.get(self.url, {'start': '2026-11-26', 'end': '2026-11-27'}).json(), [])
        self.assertEqual(self.client.get(self.url, {'start': '2026-11-24', 'end': '2026-11-25'}).json(), [])

    def test_cancelar_conserva_evento_apagar_remove_evento_e_prazo(self):
        categoria = self.categoria_convite()
        response = self.client.post(self.url, {**self.data, 'categoria': categoria.pk, 'convite_limite_resposta': '2026-11-18'})
        url = reverse('comando_gac_evento', args=[response.json()['id']])
        period = {'start': '2026-11-01', 'end': '2026-12-01'}
        self.assertEqual(len(self.client.get(self.url, period).json()), 2)
        self.client.post(url, {'acao': 'cancelar'})
        self.assertTrue(GACEvento.objects.get().cancelado)
        self.assertEqual(len(self.client.get(self.url, period).json()), 1)
        self.client.post(url, {'acao': 'reativar'})
        self.assertEqual(len(self.client.get(self.url, period).json()), 2)
        self.client.post(url, {'acao': 'apagar'})
        self.assertFalse(GACEvento.objects.exists())
        self.assertEqual(self.client.get(self.url, period).json(), [])

    def test_prazo_desaparece_apos_resposta_e_reaparece_ao_reabrir(self):
        categoria = self.categoria_convite()
        data = {**self.data, 'categoria': categoria.pk, 'convite_limite_resposta': '2026-11-18',
                'convite_recebido': 'on', 'convite_encaminhado': 'on',
                'convite_resposta_recebida': 'on', 'convite_decisao': 'participa'}
        response = self.client.post(self.url, data)
        pk = response.json()['id']
        detail = reverse('comando_gac_evento', args=[pk])
        period = {'start': '2026-11-01', 'end': '2026-12-01'}
        self.assertEqual(len(self.client.get(self.url, period).json()), 2)
        response = self.client.post(detail, {**data, 'convite_entidade_respondida': 'on',
                                            'convite_data_envio_resposta': '2026-11-17'})
        self.assertEqual(response.status_code, 200)
        items = self.client.get(self.url, period).json()
        self.assertEqual([item['id'] for item in items], [pk])
        self.assertEqual(self.client.get(self.url, {'start': '2026-11-18', 'end': '2026-11-19'}).json(), [])
        self.assertEqual(self.client.post(detail, data).status_code, 200)
        self.assertEqual(len(self.client.get(self.url, period).json()), 2)

    def test_aviso_guia_marcha_pendente(self):
        response = self.client.post(self.url, {**self.data, 'tem_guia_marcha': 'on'})
        self.assertTrue(response.json()['extendedProps']['guia_marcha_pendente'])
        url = reverse('comando_gac_evento', args=[response.json()['id']])
        response = self.client.post(url, {**self.data, 'tem_guia_marcha': 'on', 'guia_marcha_pedida': 'on',
                                         'guia_marcha_data_pedido': '2026-11-18'})
        self.assertFalse(response.json()['extendedProps']['guia_marcha_pendente'])

    def test_categoria_convite_configuravel(self):
        url = reverse('comando_gac_categorias')
        response = self.client.post(url, {'nome': 'Presenças externas', 'cor': '#446688', 'cerimonia_externa_comandante': 'on'})
        self.assertTrue(response.json()['cerimonia_externa_comandante'])
        self.assertTrue(self.client.get(url).json()[0]['cerimonia_externa_comandante'])
        self.client.post(url, {'id': response.json()['id'], 'nome': 'Presenças externas', 'cor': '#446688'})
        self.assertFalse(GACCategoriaEvento.objects.get().cerimonia_externa_comandante)

    def test_convite_exige_etapas_por_ordem_e_decisao(self):
        categoria = self.categoria_convite()
        for extra in ({'convite_encaminhado': 'on'}, {'convite_entidade_respondida': 'on'},
                      {'convite_recebido': 'on', 'convite_encaminhado': 'on', 'convite_resposta_recebida': 'on'}):
            response = self.client.post(self.url, {**self.data, 'categoria': categoria.pk, **extra})
            self.assertEqual(response.status_code, 400)
        self.assertFalse(GACEvento.objects.exists())

    def test_convite_fluxo_completo_participa_ou_nao_e_datas_estaveis(self):
        categoria = self.categoria_convite()
        for decisao in ('participa', 'nao_participa', 'representante'):
            data = {**self.data, 'categoria': categoria.pk, 'convite_entidade': 'Entidade organizadora',
                    'convite_gesdoc': 'CONV-123'}
            response = self.client.post(self.url, data)
            self.assertEqual(response.status_code, 201)
            url = reverse('comando_gac_evento', args=[response.json()['id']])
            for stage, _ in GACEvento.CONVITE_ETAPAS:
                data[stage] = 'on'
                if stage == 'convite_resposta_recebida':
                    data['convite_decisao'] = decisao
                if stage == 'convite_entidade_respondida':
                    data['convite_data_envio_resposta'] = '2026-11-18'
                response = self.client.post(url, data)
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.json()['extendedProps'][stage + '_em'])
            self.assertEqual(response.json()['extendedProps']['convite_estado'], 'Tratamento concluído')
            self.assertFalse(response.json()['extendedProps']['cancelado'])
            evento = GACEvento.objects.get(pk=response.json()['id'])
            original = evento.convite_recebido_em
            self.client.post(url, {'acao': 'reagendar', 'inicio': '2026-11-20T11:00', 'fim': '2026-11-20T12:00'})
            evento.refresh_from_db()
            self.assertEqual(evento.convite_decisao, decisao)
            self.assertEqual(evento.convite_recebido_em, original)
            self.assertTrue(evento.convite_entidade_respondida)
            self.client.post(url, {'acao': 'cancelar'})
            evento.refresh_from_db()
            self.assertTrue(evento.convite_entidade_respondida)

    def test_convite_categoria_normal_preserva_historico_sem_aceitar_novas_etapas(self):
        response = self.client.post(self.url, {**self.data, 'convite_recebido': 'on', 'convite_entidade': 'Ignorar'})
        self.assertFalse(response.json()['extendedProps']['convite_recebido'])
        categoria = self.categoria_convite()
        evento = GACEvento.objects.get()
        url = reverse('comando_gac_evento', args=[evento.pk])
        self.client.post(url, {**self.data, 'categoria': categoria.pk, 'convite_recebido': 'on', 'convite_entidade': 'Entidade'})
        self.client.post(url, self.data)
        evento.refresh_from_db()
        self.assertTrue(evento.convite_recebido)
        self.assertEqual(evento.convite_entidade, 'Entidade')
        self.assertEqual(evento.convite_estado, '')
        response = self.client.post(url, {**self.data, 'categoria': categoria.pk, 'convite_recebido': 'on'})
        self.assertTrue(response.json()['extendedProps']['convite_recebido_em'])

    def test_convite_reabrir_etapa_limpa_data_e_decisao(self):
        categoria = self.categoria_convite()
        data = {**self.data, 'categoria': categoria.pk, 'convite_recebido': 'on', 'convite_encaminhado': 'on',
                'convite_resposta_recebida': 'on', 'convite_decisao': 'participa'}
        response = self.client.post(self.url, data)
        url = reverse('comando_gac_evento', args=[response.json()['id']])
        data.pop('convite_resposta_recebida')
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['extendedProps']['convite_decisao'], '')
        self.assertEqual(response.json()['extendedProps']['convite_resposta_recebida_em'], '')

    def pessoa(self, username, situacao):
        user = User.objects.create_user(username=username)
        pessoa, _ = PessoaVinculada.objects.get_or_create(user=user, defaults={'nome': username})
        identificacao = user.pessoa_vinculada_identificacao
        identificacao.situacao_atual = SituacoesAtuais.objects.create(situacao_atual=situacao)
        identificacao.save()
        return pessoa

    def test_participantes_ativos_externos_e_historico(self):
        ativo = self.pessoa('pessoa-ativa', 'Ativo')
        inativo = self.pessoa('pessoa-inativa', 'Inativo')
        self.assertEqual(self.client.post(self.url, {**self.data, 'participantes': [inativo.pk]}).status_code, 400)
        response = self.client.post(self.url, {**self.data, 'participantes': [ativo.pk],
                                               'participantes_externos': 'Cap. Externo — Outra unidade\nMaria — Entidade civil',
                                               'observacoes': 'Preparar documentação'})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()['extendedProps']['participantes'][0]['id'], ativo.pk)
        evento = GACEvento.objects.get()
        self.assertEqual(evento.participantes.count(), 1)
        ativo.user.pessoa_vinculada_identificacao.situacao_atual = inativo.user.pessoa_vinculada_identificacao.situacao_atual
        ativo.user.pessoa_vinculada_identificacao.save()
        url = reverse('comando_gac_evento', args=[evento.pk])
        self.assertEqual(self.client.post(url, {**self.data, 'participantes': [ativo.pk]}).status_code, 200)

    def test_guia_marcha_condicional(self):
        data = {**self.data, 'tem_guia_marcha': 'on', 'guia_marcha_pedida': 'on', 'guia_marcha_gesdoc': 'GES-123'}
        self.assertEqual(self.client.post(self.url, data).status_code, 400)
        response = self.client.post(self.url, {**data, 'guia_marcha_data_pedido': '2026-11-18'})
        self.assertEqual(response.status_code, 201)
        evento = GACEvento.objects.get()
        self.assertEqual(str(evento.guia_marcha_data_pedido), '2026-11-18')
        url = reverse('comando_gac_evento', args=[evento.pk])
        self.assertEqual(self.client.post(url, self.data).status_code, 200)
        evento.refresh_from_db()
        self.assertFalse(evento.guia_marcha_pedida)
        self.assertIsNone(evento.guia_marcha_data_pedido)
        self.assertEqual(evento.guia_marcha_gesdoc, '')

    def test_reagendamento_preserva_detalhes_cancelamento_e_reativacao(self):
        ativo = self.pessoa('participante', 'Ativo')
        self.client.post(self.url, {**self.data, 'participantes': [ativo.pk], 'participantes_externos': 'Convidado externo',
                                   'observacoes': 'Levar documentação', 'tem_guia_marcha': 'on',
                                   'guia_marcha_pedida': 'on', 'guia_marcha_data_pedido': '2026-11-17',
                                   'guia_marcha_gesdoc': 'GES-987'})
        evento = GACEvento.objects.get()
        url = reverse('comando_gac_evento', args=[evento.pk])
        move = {'acao': 'reagendar', 'inicio': '2026-11-20T11:15', 'fim': '2026-11-20T12:45'}
        self.assertEqual(self.client.post(url, move).status_code, 200)
        evento.refresh_from_db()
        self.assertEqual(evento.observacoes, 'Levar documentação')
        self.assertEqual(evento.participantes.get(), ativo)
        self.assertEqual(evento.participantes_externos, 'Convidado externo')
        self.assertEqual(evento.guia_marcha_gesdoc, 'GES-987')
        response = self.client.post(url, {'acao': 'cancelar'})
        self.assertTrue(response.json()['extendedProps']['cancelado'])
        self.assertFalse(response.json()['editable'])
        self.assertEqual(self.client.post(url, move).status_code, 400)
        evento.refresh_from_db()
        self.assertIsNotNone(evento.cancelado_em)
        self.assertEqual(evento.participantes.count(), 1)
        response = self.client.post(url, {'acao': 'reativar'})
        self.assertFalse(response.json()['extendedProps']['cancelado'])
        self.assertTrue(response.json()['editable'])
