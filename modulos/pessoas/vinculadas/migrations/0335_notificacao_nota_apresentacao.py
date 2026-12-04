from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('vinculadas', '0334_compromisso_etica_numero_nota'),
    ]

    operations = [
        migrations.RenameField(
            model_name='pessoavinculadaoutrosdados',
            old_name='compromisso_etica_numero_nota',
            new_name='numero_nota_apresentacao',
        ),
        migrations.AddField(
            model_name='pessoavinculadaoutrosdados',
            name='notificacao_nota_apresentacao_assinada',
            field=models.BooleanField(
                default=False,
                verbose_name='Assinou a Notificação de tomada de conhecimento do teor da Nota de Apresentação',
            ),
        ),
    ]
