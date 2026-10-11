from datetime import date
from unittest.mock import patch

from auditlog.context import disable_auditlog
from django.contrib.auth import get_user_model
from django.test import TestCase

from modulos.gestao.forms import ContratoMilitarForm
from .models import GestaoContratualMilitar, ContratoMilitarIntervalo


class InicioManualContratoTests(TestCase):
    def setUp(self):
        self.audit = disable_auditlog()
        self.audit.__enter__()
        self.addCleanup(self.audit.__exit__, None, None, None)
        # Evita criar todo o cadastro pessoal através dos sinais do User.
        user = get_user_model()(username='teste-contratos')
        get_user_model().objects.bulk_create([user])
        self.gestao = GestaoContratualMilitar.objects.create(
            user=user, data_incorporacao=date(2021, 5, 24),
            data_fim_instrucao_complementar=date(2021, 8, 18), regime_inicial='RC',
        )
        self.gestao.regenerar_contratos()

    def contrato(self, numero):
        return self.gestao.contratos.get(regime='RC', numero_contrato=numero)

    def alterar(self, numero, inicio):
        contrato = self.contrato(numero)
        form = ContratoMilitarForm({'data_inicio_manual': inicio}, instance=contrato)
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        self.gestao.regenerar_contratos()

    def test_inicio_manual_preserva_duracao_e_desloca_seguintes(self):
        self.alterar(1, '2021-08-20')
        self.alterar(2, '2024-08-05')
        self.assertEqual(self.contrato(1).fim_visual, date(2023, 8, 19))
        self.assertEqual(self.contrato(2).fim_visual, date(2025, 8, 4))
        self.assertEqual(self.contrato(3).data_inicio, date(2025, 8, 5))
        self.gestao.regenerar_contratos()
        self.assertEqual(self.contrato(2).data_inicio, date(2024, 8, 5))

    def test_limpar_inicio_manual_restaura_cadeia(self):
        self.alterar(2, '2024-08-05')
        self.alterar(2, '')
        self.assertEqual(self.contrato(2).data_inicio, date(2023, 8, 19))

    def test_rejeita_sobreposicao_anterior(self):
        form = ContratoMilitarForm({'data_inicio_manual': '2022-01-01'}, instance=self.contrato(2))
        self.assertFalse(form.is_valid())
        self.assertIn('data_inicio_manual', form.errors)

    def test_rejeita_sobreposicao_manual_seguinte(self):
        self.alterar(3, '2025-01-01')
        form = ContratoMilitarForm({'data_inicio_manual': '2024-08-05'}, instance=self.contrato(2))
        self.assertFalse(form.is_valid())

    def test_rejeita_intervalo_antes_do_novo_inicio(self):
        ContratoMilitarIntervalo.objects.create(
            contrato=self.contrato(2), data_inicio=date(2023, 9, 1), data_fim=date(2023, 9, 5),
        )
        form = ContratoMilitarForm({'data_inicio_manual': '2024-08-05'}, instance=self.contrato(2))
        self.assertFalse(form.is_valid())

    def test_rejeita_interrupcao_fora_do_contrato(self):
        form = ContratoMilitarForm(
            {'data_inicio_manual': '2024-08-05', 'data_interrupcao': '2024-01-01'},
            instance=self.contrato(2),
        )
        self.assertFalse(form.is_valid())

    def test_alertas_usam_inicio_manual_tambem_no_hiato(self):
        self.alterar(2, '2024-08-05')
        with patch('modulos.pessoas.vinculadas.models.timezone.localdate', return_value=date(2024, 6, 1)):
            self.assertIsNone(self.gestao.contrato_atual)
            self.assertEqual(self.gestao.contrato_seguinte_ao_atual.pk, self.contrato(2).pk)
            self.assertTrue(self.gestao.alerta_renovacao_ativo)
            self.assertTrue(self.contrato(2).mostrar_alerta_renovacao_index)
        self.assertEqual(self.contrato(2).data_inicio_alerta_renovacao, date(2024, 5, 7))

    def test_fim_natural_para_rce_considera_hiato(self):
        self.alterar(2, '2024-08-05')
        self.assertEqual(self.gestao._fim_natural_cadeia_rv_rc(), self.contrato(5).data_fim)

    def test_rce_manual_preserva_total_de_duracoes(self):
        self.gestao.regime_inicial = 'RCE'
        self.gestao.rce_total_anos_maximos_transicao = 14
        self.gestao.save()
        self.gestao.regenerar_contratos()
        segundo = self.gestao.contratos.get(regime='RCE', numero_contrato=2)
        form = ContratoMilitarForm({'data_inicio_manual': '2026-08-19'}, instance=segundo)
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        self.gestao.regenerar_contratos()
        self.gestao.regenerar_contratos()
        segundo.refresh_from_db()
        self.assertEqual(segundo.data_inicio, date(2026, 8, 19))
        self.assertEqual(segundo.fim_visual, date(2028, 8, 18))
        self.assertEqual(sum(c.duracao_anos for c in self.gestao.contratos.all()), 14)

    def test_rv_manual_desloca_primeiro_rc(self):
        self.gestao.regime_inicial = 'RV'
        self.gestao.save()
        self.gestao.regenerar_contratos()
        rv = self.gestao.contratos.get(regime='RV')
        form = ContratoMilitarForm({'data_inicio_manual': '2021-06-01'}, instance=rv)
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        self.gestao.regenerar_contratos()
        self.assertEqual(self.contrato(1).data_inicio, date(2022, 6, 1))
