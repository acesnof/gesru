from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('vinculadas', '0319_pessoavinculadapedidosautorizacao_criado_por')]

    operations = [
        migrations.AddConstraint(
            model_name='formandosformacaoemcurso',
            constraint=models.UniqueConstraint(fields=('user', 'formacao_em_curso'), name='unique_formando_user_curso'),
        ),
    ]
