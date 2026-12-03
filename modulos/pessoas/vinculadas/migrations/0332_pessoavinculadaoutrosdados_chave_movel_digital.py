from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('vinculadas', '0331_formandosperfil_entrada_gesdoc'),
    ]

    operations = [
        migrations.AddField(
            model_name='pessoavinculadaoutrosdados',
            name='chave_movel_digital_valida',
            field=models.BooleanField(default=False, verbose_name='Assinatura/Chave Móvel Digital válida'),
        ),
    ]
