from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('vinculadas', '0330_formandosperfil_observacoes_listagem'),
    ]

    operations = [
        migrations.AddField(
            model_name='formandosperfil',
            name='entrada_gesdoc',
            field=models.CharField(blank=True, default='', max_length=255, verbose_name='Entrada GesDoc/Documentação'),
        ),
    ]
