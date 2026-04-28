from django import template

register = template.Library()


@register.filter
def get_item(dicionario, chave):
    try:
        return dicionario.get(chave)
    except Exception:
        return None


@register.filter
def filter_by_ids(queryset, ids):
    """Filtra um queryset ou lista pelos IDs recebidos."""
    try:
        return [obj for obj in queryset if obj.id in ids]
    except Exception:
        return []


@register.filter
def split(value, sep=","):
    """
    Divide uma string por um separador e devolve uma lista.
    Ex:
      "Cama,Armário,Outro"|split:","  -> ["Cama", "Armário", "Outro"]

    - Remove espaços extra em cada item
    - Se vier None, devolve lista vazia
    """
    if value is None:
        return []
    if not isinstance(value, str):
        value = str(value)

    parts = value.split(sep)
    return [p.strip() for p in parts if p.strip()]


@register.filter
def get_item(dictionary, key):
    return dictionary.get(key)


@register.filter
def get_item(dicionario, chave):
    return dicionario.get(chave)


@register.filter
def to_alpha(value):
    return chr(96 + int(value))
