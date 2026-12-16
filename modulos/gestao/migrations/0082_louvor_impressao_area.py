from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('gestao', '0081_louvor_tamanho_ordem_servico'),
    ]

    operations = [
        migrations.AddField(
            model_name='louvorimpressao',
            name='area',
            field=models.CharField(db_index=True, default='secpes', max_length=20, verbose_name='Área'),
        ),
    ]
