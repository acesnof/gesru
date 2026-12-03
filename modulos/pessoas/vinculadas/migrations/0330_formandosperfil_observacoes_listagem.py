from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('vinculadas', '0329_controlo_ferias_anos'),
    ]

    operations = [
        migrations.AddField(
            model_name='formandosperfil',
            name='observacoes_listagem',
            field=models.TextField(blank=True, default='', verbose_name='Observações'),
        ),
    ]
