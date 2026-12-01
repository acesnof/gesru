"""Gabinetes da SecForm passam a SecFormGabinete (geridos na aplicação, com pessoas associadas).

Copia os gabinetes de OfertaFormativaGabinetes mantendo os ids, religa a Oferta Formativa (FK)
e os Formadores Internos (M2M) e apaga o modelo antigo.
"""
from django.db import migrations, models
import django.db.models.deletion


def copiar_gabinetes(apps, schema_editor):
    Antigo = apps.get_model('vinculadas', 'OfertaFormativaGabinetes')
    Novo = apps.get_model('vinculadas', 'SecFormGabinete')
    for ordem, g in enumerate(Antigo.objects.order_by('id'), start=1):
        Novo.objects.create(id=g.id, nome=g.gabinete or '', area=g.area, ordem=ordem)
    if schema_editor.connection.vendor == 'postgresql':
        tabela = Novo._meta.db_table
        with schema_editor.connection.cursor() as c:
            c.execute(f"SELECT setval(pg_get_serial_sequence('{tabela}', 'id'), COALESCE((SELECT MAX(id) FROM {tabela}), 1))")


def copiar_formadores(apps, schema_editor):
    Formador = apps.get_model('vinculadas', 'FormadoresInternos')
    for f in Formador.objects.all():
        ids = list(f.gabinete.values_list('id', flat=True))
        if ids:
            f.gabinete_novo.set(ids)


class Migration(migrations.Migration):

    dependencies = [
        ('vinculadas', '0325_formadores_ativo_ano_2020'),
    ]

    operations = [
        migrations.CreateModel(
            name='SecFormGabinete',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nome', models.CharField(max_length=255, verbose_name='Gabinete')),
                ('area', models.CharField(blank=True, max_length=255, null=True, verbose_name='Área')),
                ('descricao', models.CharField(blank=True, max_length=1000, null=True, verbose_name='Descrição')),
                ('ordem', models.PositiveIntegerField(default=0, verbose_name='Ordem')),
                ('pessoas', models.ManyToManyField(blank=True, related_name='secform_gabinetes', to='vinculadas.pessoavinculada', verbose_name='Pessoas')),
            ],
            options={
                'verbose_name': 'Secção de Formação - Gabinete',
                'verbose_name_plural': 'Secção de Formação - Gabinetes',
                'ordering': ['ordem', 'id'],
            },
        ),
        migrations.RunPython(copiar_gabinetes, migrations.RunPython.noop),
        # Oferta Formativa: mesmos ids, só muda o modelo de destino
        migrations.AlterField(
            model_name='ofertaformativa',
            name='gabinete',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='oferta_formativa_gabinete', to='vinculadas.secformgabinete', verbose_name='Gabinete'),
        ),
        # Formadores Internos: M2M novo, copiar, trocar
        migrations.AddField(
            model_name='formadoresinternos',
            name='gabinete_novo',
            field=models.ManyToManyField(blank=True, related_name='formadores_internos', to='vinculadas.secformgabinete', verbose_name='Gabinete'),
        ),
        migrations.RunPython(copiar_formadores, migrations.RunPython.noop),
        migrations.RemoveField(
            model_name='formadoresinternos',
            name='gabinete',
        ),
        migrations.RenameField(
            model_name='formadoresinternos',
            old_name='gabinete_novo',
            new_name='gabinete',
        ),
        migrations.DeleteModel(
            name='OfertaFormativaGabinetes',
        ),
    ]
