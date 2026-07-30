from django.test import TestCase

from modulos.gestao.v_views.views_em_sois import (
    _cm_requisicoes_queryset,
    _cm_stock_rows,
)
from modulos.pessoas.vinculadas.models import (
    SOISEntregaMaterial,
    SOISMaterial,
    SOISRequisicaoMaterial,
)


class ControloMaterialStockTests(TestCase):
    def test_totais_sao_calculados_sem_multiplicar_movimentos(self):
        material = SOISMaterial.objects.create(material="Papel")
        SOISRequisicaoMaterial.objects.create(
            material=material,
            quantidade_requisitada=10,
            quantidade_recebida=7,
        )
        SOISRequisicaoMaterial.objects.create(
            material=material,
            quantidade_requisitada=5,
            quantidade_recebida=2,
        )
        SOISEntregaMaterial.objects.create(
            material=material,
            quantidade_entregue=3,
        )
        SOISEntregaMaterial.objects.create(
            material=material,
            quantidade_entregue=1,
        )

        resultado = _cm_stock_rows()

        self.assertEqual(len(resultado), 1)
        linha = resultado[0]
        self.assertEqual(linha.total_requisitado, 15)
        self.assertEqual(linha.total_recebido, 9)
        self.assertEqual(linha.pendente_receber, 0)
        self.assertEqual(linha.total_entregue, 4)
        self.assertEqual(linha.stock_atual, 5)

    def test_pendente_inclui_apenas_requisicoes_sem_qualquer_rececao(self):
        material = SOISMaterial.objects.create(material="Envelopes")
        sem_valor_recebido = SOISRequisicaoMaterial.objects.create(
            material=material,
            quantidade_requisitada=8,
            quantidade_recebida=None,
        )
        recebido_zero = SOISRequisicaoMaterial.objects.create(
            material=material,
            quantidade_requisitada=5,
            quantidade_recebida=0,
        )
        SOISRequisicaoMaterial.objects.create(
            material=material,
            quantidade_requisitada=10,
            quantidade_recebida=3,
        )
        SOISRequisicaoMaterial.objects.create(
            material=material,
            quantidade_requisitada=4,
            quantidade_recebida=4,
        )

        linha = _cm_stock_rows()[0]
        requisicoes_pendentes = set(
            _cm_requisicoes_queryset().values_list("pk", flat=True)
        )

        self.assertEqual(linha.total_requisitado, 27)
        self.assertEqual(linha.total_recebido, 7)
        self.assertEqual(linha.pendente_receber, 13)
        self.assertSetEqual(
            requisicoes_pendentes,
            {sem_valor_recebido.pk, recebido_zero.pk},
        )

    def test_material_sem_movimentos_apresenta_totais_a_zero(self):
        SOISMaterial.objects.create(material="Caneta")

        linha = _cm_stock_rows()[0]

        self.assertEqual(linha.total_requisitado, 0)
        self.assertEqual(linha.total_recebido, 0)
        self.assertEqual(linha.pendente_receber, 0)
        self.assertEqual(linha.total_entregue, 0)
        self.assertEqual(linha.stock_atual, 0)

    def test_stock_nunca_apresenta_valores_negativos(self):
        material = SOISMaterial.objects.create(material="Marcadores")
        SOISRequisicaoMaterial.objects.create(
            material=material,
            quantidade_requisitada=2,
            quantidade_recebida=2,
        )
        SOISEntregaMaterial.objects.create(
            material=material,
            quantidade_entregue=5,
        )

        linha = _cm_stock_rows()[0]

        self.assertEqual(linha.total_recebido, 2)
        self.assertEqual(linha.total_entregue, 5)
        self.assertEqual(linha.stock_atual, 0)
