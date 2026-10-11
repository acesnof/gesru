from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('gestao', '0055_separador_licencas_sig')]

    operations = [
        migrations.AlterField(
            model_name='separadorlicencassig',
            name='nome',
            field=models.CharField(max_length=50),
        ),
    ]
