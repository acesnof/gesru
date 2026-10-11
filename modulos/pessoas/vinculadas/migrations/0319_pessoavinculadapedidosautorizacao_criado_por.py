from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ('vinculadas', '0318_contratomilitar_data_inicio_manual'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name='pessoavinculadapedidosautorizacao',
            name='criado_por',
            field=models.ForeignKey(
                blank=True, editable=False, null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name='pedidos_autorizacao_submetidos',
                to=settings.AUTH_USER_MODEL, verbose_name='Requerido por',
            ),
        ),
    ]
