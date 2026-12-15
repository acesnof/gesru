"""Datas no formato militar: 15DEC26 → «15Dec26» (meses abreviados como no Exército: Jan, Fev, …, Dec).

Carregado como «builtin» dos templates (settings TEMPLATES.OPTIONS.builtins): usa-se em qualquer template sem {% load %}."""
import datetime

from django import template
from django.utils import timezone

register = template.Library()

MESES = ('Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dec')


@register.filter
def data_militar(valor):
    """Substitui o antigo |date:'dMy' (que em português dava «Dez»): 15Dec26."""
    if not valor:
        return ''
    if isinstance(valor, datetime.datetime):
        if timezone.is_aware(valor):
            valor = timezone.localtime(valor)
        valor = valor.date()
    if not isinstance(valor, datetime.date):
        return valor
    return '{:02d}{}{:%y}'.format(valor.day, MESES[valor.month - 1], valor)
