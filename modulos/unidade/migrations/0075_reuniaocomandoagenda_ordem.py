from django.db import migrations, models


def ordenar_agenda_existente(apps, schema_editor):
    Agenda = apps.get_model("unidade", "ReuniaoComandoAgenda")
    # Os IDs preservam a ordem de criação dentro de cada reunião.
    Agenda.objects.using(schema_editor.connection.alias).update(ordem=models.F("id"))


class Migration(migrations.Migration):
    dependencies = [("unidade", "0074_alter_passarexpedienteanexo_ficheiro")]

    operations = [
        migrations.AddField(
            model_name="reuniaocomandoagenda",
            name="ordem",
            field=models.PositiveIntegerField(default=0, verbose_name="Ordem"),
        ),
        migrations.RunPython(ordenar_agenda_existente, migrations.RunPython.noop),
        migrations.AlterModelOptions(
            name="reuniaocomandoagenda",
            options={
                "ordering": ["ordem", "id"],
                "verbose_name": "Reunião do Comando - Ata - Agenda",
                "verbose_name_plural": "Reuniões do Comando - Ata - Agenda",
            },
        ),
    ]
