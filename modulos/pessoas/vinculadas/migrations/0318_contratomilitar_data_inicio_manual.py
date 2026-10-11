from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('vinculadas', '0317_pessoavinculadapedidosautorizacao_criado_em')]

    operations = [
        migrations.AddField(
            model_name='contratomilitar',
            name='data_inicio_manual',
            field=models.DateField(blank=True, null=True, verbose_name='Data de início manual'),
        ),
    ]
