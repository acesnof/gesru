from django.conf import settings
from django.db import migrations


class Migration(migrations.Migration):
    """Novo sistema de Guias de Marcha: os modelos passam a chamar-se GuiaDeMarcha… (guias_de_marcha)."""

    dependencies = [
        ('vinculadas', '0349_guias_marcha_pedidos_numero'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.RenameModel('GuiaMarchaPedido', 'GuiaDeMarchaPedido'),
        migrations.RenameModel('GuiaMarchaPedidoPessoa', 'GuiaDeMarchaPedidoPessoa'),
        migrations.RenameModel('GuiaMarchaPedidoIndicacao', 'GuiaDeMarchaPedidoIndicacao'),
    ]
