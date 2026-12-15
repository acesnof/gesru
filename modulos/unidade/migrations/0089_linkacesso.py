from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('unidade', '0088_gastos_agua_limites_noite'),
    ]

    operations = [
        migrations.CreateModel(
            name='LinkAcesso',
            fields=[
                ('chave', models.CharField(max_length=40, primary_key=True, serialize=False)),
                ('url', models.CharField(max_length=500, verbose_name='Link')),
            ],
            options={
                'verbose_name': 'Link de acesso',
                'verbose_name_plural': 'Links de acesso',
            },
        ),
    ]
