from datetime import datetime, timezone as datetime_timezone

from django.template import Context, Template
from django.test import SimpleTestCase, override_settings
from django.utils import timezone
from django.test import RequestFactory, TestCase
from auditlog.context import disable_auditlog

from modulos.unidade.models import ReuniaoComando, ReuniaoComandoAgenda

from modulos.unidade.v_views.views_unidade_reuniao_comando import (
    _custom_date_format_pt,
    _data_extenso_pt,
    _grupo_data_hora_pt,
    _ler_data_hora_reuniao,
    unidade_reuniao_comando_agenda_guardar,
    unidade_reuniao_comando_agenda_ordenar,
)


@override_settings(TIME_ZONE="Europe/Lisbon", USE_TZ=True)
class ReuniaoComandoHorasTests(SimpleTestCase):
    def test_horas_escolhidas_preservadas_no_verao_e_inverno(self):
        with timezone.override("Europe/Lisbon"):
            for mes, abreviatura in ((1, "JAN"), (7, "JUL")):
                for hora in ("09:30", "11:45"):
                    with self.subTest(mes=mes, hora=hora):
                        escolhida = f"2026-{mes:02d}-15T{hora}"
                        valor = _ler_data_hora_reuniao(escolhida)
                        # Simula o valor UTC devolvido pela base de dados.
                        guardada = valor.astimezone(datetime_timezone.utc)
                        esperado = f"15{hora.replace(':', '')}{abreviatura}26"
                        self.assertTrue(timezone.is_aware(valor))
                        self.assertEqual(_grupo_data_hora_pt(guardada), esperado)
                        template = Template(
                            "{% load tz custom_filters %}"
                            "{{ valor|localtime|grupo_data_hora }}"
                        )
                        self.assertEqual(template.render(Context({"valor": guardada})), esperado)
                        # O formulário de edição deve recuperar a mesma hora.
                        template = Template('{{ valor|date:"Y-m-d\\TH:i" }}')
                        self.assertEqual(template.render(Context({"valor": guardada})), escolhida)

    def test_data_local_preservada_perto_da_meia_noite(self):
        with timezone.override("Europe/Lisbon"):
            valor = _ler_data_hora_reuniao("2026-07-01T00:15")
            guardada = valor.astimezone(datetime_timezone.utc)
            self.assertEqual(guardada.day, 30)
            self.assertEqual(_grupo_data_hora_pt(guardada), "010015JUL26")
            self.assertEqual(_custom_date_format_pt(guardada), "01JUL26")
            self.assertEqual(_data_extenso_pt(guardada), "Porto, 01 de julho de 2026.")

    def test_formatacao_aceita_data_sem_fuso(self):
        self.assertEqual(_grupo_data_hora_pt(datetime(2026, 7, 15, 9, 30)), "150930JUL26")


class ReuniaoComandoAgendaOrdemTests(TestCase):
    def setUp(self):
        self.auditlog = disable_auditlog()
        self.auditlog.__enter__()
        self.addCleanup(self.auditlog.__exit__, None, None, None)
        self.factory = RequestFactory()
        self.reuniao = ReuniaoComando.objects.create(numero=1)
        self.itens = [
            ReuniaoComandoAgenda.objects.create(reuniao_comando=self.reuniao, item=texto, ordem=ordem)
            for ordem, texto in enumerate(("Primeiro", "Segundo", "Terceiro"), start=1)
        ]

    def ordenar(self, ids):
        request = self.factory.post("/", {"reuniao_id": self.reuniao.id, "itens[]": ids})
        # As duas camadas exteriores verificam autenticação e permissões.
        return unidade_reuniao_comando_agenda_ordenar.__wrapped__.__wrapped__(request)

    def test_ordem_persistida_e_usada_pela_relacao(self):
        ids = [item.id for item in reversed(self.itens)]
        self.assertEqual(self.ordenar(ids).status_code, 200)
        self.assertEqual(list(self.reuniao.reuniaocomandoagenda_set.values_list("id", flat=True)), ids)
        self.itens[0].item = "Primeiro editado"
        self.itens[0].save(update_fields=["item"])
        self.assertEqual(list(self.reuniao.reuniaocomandoagenda_set.values_list("id", flat=True)), ids)

    def test_rejeita_itens_duplicados_em_falta_ou_de_outra_reuniao(self):
        outra = ReuniaoComando.objects.create(numero=2)
        estranho = ReuniaoComandoAgenda.objects.create(reuniao_comando=outra, item="Outra agenda")
        ids = [item.id for item in self.itens]
        for invalidos in ([ids[0], ids[0], ids[2]], ids[:-1], [ids[0], ids[1], estranho.id], ["inválido"]):
            with self.subTest(ids=invalidos):
                self.assertEqual(self.ordenar(invalidos).status_code, 400)
                self.assertEqual(list(self.reuniao.reuniaocomandoagenda_set.values_list("id", flat=True)), ids)

    def test_novos_itens_ficam_no_fim_apos_reordenar(self):
        ids = [item.id for item in reversed(self.itens)]
        self.ordenar(ids)
        request = self.factory.post("/", {"reuniao_id": self.reuniao.id, "item": "Novo"})
        response = unidade_reuniao_comando_agenda_guardar.__wrapped__.__wrapped__(request)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(self.reuniao.reuniaocomandoagenda_set.values_list("item", flat=True)), ["Terceiro", "Segundo", "Primeiro", "Novo"])

    def test_ordenacao_exige_post(self):
        request = self.factory.get("/")
        self.assertEqual(unidade_reuniao_comando_agenda_ordenar.__wrapped__.__wrapped__(request).status_code, 405)
