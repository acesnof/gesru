from django import template

from modulos.unidade.models import ViaturaParqueAuto

register = template.Library()


@register.simple_tag
def gestao_auto_menu(user):
    """Dados do menu «Gestão Auto»: parques visíveis e se o utilizador gere todos (SecLog/administradores).

    O menu só aparece a quem gere os parques ou é chefe/funcionário de algum.
    """
    gestor = ViaturaParqueAuto.gere_todos(user)
    parques = list(ViaturaParqueAuto.visiveis_para(user).only('pk', 'nome', 'abreviatura'))
    return {'mostrar': gestor or bool(parques), 'gestor': gestor, 'parques': parques}
