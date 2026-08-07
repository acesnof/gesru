from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('vinculadas', '0314_pessoavinculadaescalasservicoprevisaotroca'),
    ]

    operations = [
        migrations.AddField(
            model_name='pessoavinculadaescalasservico',
            name='dias_ate_primeiro_servico',
            field=models.PositiveSmallIntegerField(
                default=7,
                verbose_name='Dias até ao primeiro serviço',
            ),
        ),
    ]
