from django.db import migrations

QOP_UNIDADE = 'REGIMENTO DE TRANSMISSÕES'

# (função, ordem, como encontrar a pessoa no QOP da unidade)
FUNCOES = [
    ('O Comandante', 1, {'numero_ordem': 1}),
    ('O Comandante, em suplência', 2, None),
    ('O 2º Comandante', 3, {'cargo__iexact': '2º Comandante', 'referencia__referencia_superior__isnull': True}),
    ('O 2º Comandante, em suplência', 4, None),
    ('O Comandante em exercício de funções', 5, None),
]


def criar(apps, schema_editor):
    assinatura = apps.get_model('administracao', 'AssinaturaRequerimento')
    cargo = apps.get_model('qop', 'QOPCargoPostoPessoal')
    for funcao, ordem, filtro in FUNCOES:
        user_id = None
        if filtro:
            encontrado = (
                cargo.objects.filter(qop__nome__iexact=QOP_UNIDADE, qop__ativo=True,
                                     pessoa_vinculada__isnull=False, **filtro)
                .values_list('pessoa_vinculada__user_id', flat=True).first()
            )
            user_id = encontrado
        assinatura.objects.get_or_create(funcao=funcao, defaults={'ordem': ordem, 'user_id': user_id})


def remover(apps, schema_editor):
    apps.get_model('administracao', 'AssinaturaRequerimento').objects.filter(
        funcao__in=[funcao for funcao, _, _ in FUNCOES]
    ).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('administracao', '0109_assinatura_requerimento'),
        ('qop', '0012_subunidadecorrespondenciaqop'),
    ]

    operations = [
        migrations.RunPython(criar, remover),
    ]
