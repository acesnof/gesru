"""Cria os tipos de material a partir dos que estavam fixos e dos que já existem no material."""
from django.db import migrations

FIXOS = ['Escritório', 'Cave', 'Limpeza', 'Diversos']


def criar(apps, schema_editor):
    Tipo = apps.get_model('gestao', 'TipoMaterialRequisicao')
    Material = apps.get_model('gestao', 'MaterialRequisicao')
    existentes = [t for t in Material.objects.exclude(tipo__isnull=True).exclude(tipo='').values_list('tipo', flat=True).distinct()]
    nomes = FIXOS + sorted(t for t in set(existentes) if t not in FIXOS)
    for ordem, nome in enumerate(nomes, start=1):
        Tipo.objects.get_or_create(nome=nome, defaults={'ordem': ordem})


class Migration(migrations.Migration):

    dependencies = [
        ('gestao', '0071_tipo_material_requisicao'),
    ]

    operations = [
        migrations.RunPython(criar, migrations.RunPython.noop),
    ]
