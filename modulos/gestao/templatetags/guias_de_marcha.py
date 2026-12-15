from django import template
from django.template.defaultfilters import date as formatar_data
from django.utils.html import format_html

register = template.Library()


@register.filter
def gm_data_hora(valor):
    """Nas tabelas das Guias de Marcha: a data e, por baixo, a hora em letra mais pequena e a negrito."""
    if not valor:
        return ''
    return format_html('{}<span class="d-block fw-bold small lh-1">{}</span>', formatar_data(valor, 'd/m/Y'), formatar_data(valor, 'H:i'))


@register.filter
def gm_via(guia):
    """Nas tabelas: a via e, por baixo, o complemento (ex.: a matrícula) em letra mais pequena e a negrito."""
    if not guia.via_complemento:
        return guia.via
    return format_html('{}<span class="d-block fw-bold small lh-1">{}</span>', guia.via, guia.via_complemento)


@register.filter
def gm_identificacao_curta(guia):
    """Nas tabelas: NIM, posto, só o primeiro e o último nome e / subunidade (a guia guarda a identificação completa)."""
    titular = guia.titular
    partes = (titular.nome or '').split()
    nome = ' '.join([partes[0], partes[-1]]) if len(partes) > 1 else ' '.join(partes)
    subunidade = guia.titular_identificacao.rsplit(' / ', 1)[1] if ' / ' in guia.titular_identificacao else ''
    texto = '{} {}'.format(titular.nim_posto_forma_arma, nome).strip()
    return '{} / {}'.format(texto, subunidade) if subunidade else texto
