from datetime import date

from auditlog.context import disable_auditlog
from django.contrib.auth import get_user_model
from django.test import TestCase

from modulos.administracao.models import SituacoesAtuais, Subunidades
from .models import PessoaVinculadaColocacaoGeral, PessoaVinculadaIdentificacao


class SituacaoColocacaoTests(TestCase):
    def setUp(self):
        audit = disable_auditlog()
        audit.__enter__()
        self.addCleanup(audit.__exit__, None, None, None)
        user = get_user_model()(username='teste-situacao-colocacao')
        get_user_model().objects.bulk_create([user])
        self.ativo = SituacoesAtuais.objects.create(situacao_atual='Ativo')
        self.identificacao = PessoaVinculadaIdentificacao.objects.create(
            user=user, situacao_atual=self.ativo
        )
        self.subunidade = Subunidades.objects.create(abreviatura='SU')
        self.colocacao = PessoaVinculadaColocacaoGeral.objects.create(
            user=user, subunidade=self.subunidade,
            data_colocacao_subunidade=date(2026, 1, 1),
        )

    def test_retirar_subunidade_transfere_e_limpa_data(self):
        self.colocacao.subunidade = None
        self.colocacao.save(update_fields=['subunidade'])
        self.identificacao.refresh_from_db()
        self.colocacao.refresh_from_db()
        self.assertEqual(self.identificacao.situacao_atual.situacao_atual, 'Transferido')
        self.assertIsNone(self.colocacao.data_colocacao_subunidade)

    def test_situacao_inativa_limpa_colocacao_sem_ser_substituida(self):
        self.identificacao.situacao_atual = SituacoesAtuais.objects.create(situacao_atual='Reserva')
        self.identificacao.save(update_fields=['situacao_atual'])
        self.colocacao.refresh_from_db()
        self.identificacao.refresh_from_db()
        self.assertIsNone(self.colocacao.subunidade_id)
        self.assertIsNone(self.colocacao.data_colocacao_subunidade)
        self.assertEqual(self.identificacao.situacao_atual.situacao_atual, 'Reserva')

    def test_ativo_e_adido_preservam_colocacao(self):
        for nome in ('Ativo', 'Adido'):
            with self.subTest(situacao=nome):
                self.identificacao.situacao_atual = SituacoesAtuais.objects.get_or_create(situacao_atual=nome)[0]
                self.identificacao.save()
                self.colocacao.refresh_from_db()
                self.assertEqual(self.colocacao.subunidade_id, self.subunidade.pk)
                self.assertEqual(self.colocacao.data_colocacao_subunidade, date(2026, 1, 1))

    def test_guardar_sem_subunidade_anterior_nao_transfere(self):
        PessoaVinculadaColocacaoGeral.objects.filter(pk=self.colocacao.pk).update(subunidade=None)
        self.colocacao.refresh_from_db()
        self.colocacao.save()
        self.identificacao.refresh_from_db()
        self.assertEqual(self.identificacao.situacao_atual_id, self.ativo.pk)

    def test_save_parcial_ignora_alteracoes_nao_guardadas(self):
        self.colocacao.subunidade = None
        self.colocacao.save(update_fields=['cmd_seccmd'])
        self.identificacao.situacao_atual = SituacoesAtuais.objects.create(situacao_atual='Reserva')
        self.identificacao.save(update_fields=['observacoes'])
        self.identificacao.refresh_from_db()
        self.colocacao.refresh_from_db()
        self.assertEqual(self.identificacao.situacao_atual_id, self.ativo.pk)
        self.assertEqual(self.colocacao.subunidade_id, self.subunidade.pk)
