from django import template
from django.contrib.auth.models import Group
from modulos.pessoas.vinculadas.models import PessoaVinculadaPedidosAutorizacao

register = template.Library()


@register.filter(name='has_group')
def has_group(user, group_name):
    group = Group.objects.get(name=group_name)
    return True if group in user.groups.all() else False


@register.simple_tag
def pedidos_autorizacao_pendentes(user):
    if not getattr(user, 'is_authenticated', False):
        return 0
    return PessoaVinculadaPedidosAutorizacao.objects.filter(
        quem_autoriza=user,
        estado=PessoaVinculadaPedidosAutorizacao.ESTADO_PENDENTE,
    ).count()
