from django.db import migrations

TITULO = 'Oferecimento para curso'
TEXTO = (
    'O militar é merecedor e é do interesse da unidade que o militar frequente o curso.\n'
    'Propõe-se que seja considerado o oferecimento.'
)


def criar(apps, schema_editor):
    modelo = apps.get_model('administracao', 'ModeloPropostaRequerimento')
    modelo.objects.get_or_create(titulo=TITULO, defaults={'texto': TEXTO, 'ordem': 1})


def remover(apps, schema_editor):
    apps.get_model('administracao', 'ModeloPropostaRequerimento').objects.filter(titulo=TITULO).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('administracao', '0107_modelo_proposta_requerimento'),
    ]

    operations = [
        migrations.RunPython(criar, remover),
    ]
