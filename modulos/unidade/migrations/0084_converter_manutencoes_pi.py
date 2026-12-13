"""Converte as manutenções do modelo anterior (uma manutenção para vários materiais) em planos por material
e intervenções (execuções dos planos)."""
from dateutil.relativedelta import relativedelta
from django.db import migrations


def converter(apps, schema_editor):
    Manutencao = apps.get_model("unidade", "ManutencaoMaterialInformatico")
    Plano = apps.get_model("unidade", "PlanoManutencaoMaterialInformatico")
    Intervencao = apps.get_model("unidade", "IntervencaoMaterialInformatico")
    tipos_validos = {"PREVENTIVA", "LIMPEZA", "SUBSTITUICAO", "SOFTWARE", "REINSTALACAO", "UPGRADE", "CORRETIVA", "DIAGNOSTICO", "GARANTIA", "OUTRA"}

    for m in Manutencao.objects.exclude(estado="CANCELADA"):
        tipo = m.tipo if m.tipo in tipos_validos else "OUTRA"
        aberta = m.estado in ("PLANEADA", "EM_CURSO")
        cria_plano = aberta or bool(m.periodicidade_meses)
        for item in m.itens.all():
            plano = None
            if cria_plano:
                plano = Plano.objects.create(
                    material_id=item.material_id, designacao=m.titulo, tipo=tipo,
                    periodicidade_meses=m.periodicidade_meses,
                    data_primeira=m.data_prevista or m.data_conclusao or m.criado_em.date(),
                    tecnico_id=m.tecnico_id, observacoes=m.descricao or "", criado_por_id=m.criado_por_id,
                )
            if m.estado == "CONCLUIDA" and item.estado == "CONCLUIDO" and m.data_conclusao:
                Intervencao.objects.create(
                    material_id=item.material_id, plano=plano, tipo=tipo, titulo=m.titulo, data=m.data_conclusao,
                    descricao="\n".join(x for x in [m.trabalho_realizado, item.observacoes] if x),
                    tecnico_id=m.tecnico_id, entidade_externa=m.entidade_externa or "", criado_por_id=m.criado_por_id,
                )
            if plano:  # datas calculadas (o save() do modelo histórico não corre a lógica do modelo)
                ultima = plano.execucoes.order_by("-data").values_list("data", flat=True).first()
                plano.data_ultima = ultima
                if ultima is None:
                    plano.data_proxima = plano.data_primeira
                else:
                    plano.data_proxima = ultima + relativedelta(months=plano.periodicidade_meses) if plano.periodicidade_meses else None
                plano.save(update_fields=["data_ultima", "data_proxima"])


class Migration(migrations.Migration):
    dependencies = [("unidade", "0083_planos_intervencoes_pi")]
    operations = [migrations.RunPython(converter, migrations.RunPython.noop)]
