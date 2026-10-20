from modulos.pessoas.vinculadas.models import *
import locale
from django import template
from datetime import datetime, date
from django.template.defaultfilters import date as django_date

register = template.Library()
MESES_MILITARES = ("JAN", "FEV", "MAR", "ABR", "MAI", "JUN",
                   "JUL", "AGO", "SET", "OUT", "NOV", "DEC")


@register.filter
def data_curta_militar(value):
    """Formato dMy do relatório, com Dec em dezembro e sem alterar o locale."""
    if not isinstance(value, (datetime, date)):
        return ""
    if value.month == 12:
        return f"{value.day:02d}{MESES_MILITARES[11].capitalize()}{value.year % 100:02d}"
    return django_date(value, 'dMy')


@register.filter
def custom_date_format(value):
    if not value or not isinstance(value, (datetime, date)):
        return value  # Retorna o valor original se não for uma data válida

    try:
        # Define a localidade para Português de Portugal
        locale.setlocale(locale.LC_TIME, 'pt_PT.utf8')
    except locale.Error:
        return value  # Retorna o valor original se a localidade não for suportada

    # Formata a data no formato desejado (dia, mês abreviado, ano)
    formatted_date = value.strftime('%d%b%y')  # Exemplo: 02dez24

    # Garante que apenas o mês fique em maiúsculas
    formatted_date = formatted_date[:2] + formatted_date[2:5].upper() + formatted_date[5:]

    return formatted_date


@register.filter
def grupo_data_hora(value):
    """
    Formato:
    120730DEC26

    Significa:
    dia 12, 07h30, DEC, ano 26
    """
    if not value or not isinstance(value, datetime):
        return value

    meses = {
        1: "JAN",
        2: "FEV",
        3: "MAR",
        4: "ABR",
        5: "MAI",
        6: "JUN",
        7: "JUL",
        8: "AGO",
        9: "SET",
        10: "OUT",
        11: "NOV",
        12: "DEC",
    }

    dia = value.strftime("%d")
    hora_min = value.strftime("%H%M")
    mes = meses[value.month]
    ano = value.strftime("%y")

    return f"{dia}{hora_min}{mes}{ano}"


@register.filter(name='filter_situacao_diaria_licenca')
def filter_situacao_diaria_licenca(pessoa, day):
    periodos = pessoa.pessoa_vinculada_situacao_diaria_individual.all()

    relevant_periods = periodos.filter(
        Q(data_hora_inicio__date__lte=day) & Q(data_hora_fim__date__gt=day) & Q(anulado=False) & Q(transitar=False) &
        Q(situacao_diaria__situacao="Licença") &
        (~Q(artigo__codigo_artigo="FAAM") |
         ~Q(artigo__codigo_artigo="ACTM") |
         ~Q(artigo__codigo_artigo="FACM") |
         ~Q(artigo__codigo_artigo="FTSM") |
         ~Q(artigo__codigo_artigo="FAAC") |
         ~Q(artigo__codigo_artigo="FACC") |
         ~Q(artigo__codigo_artigo="FTSC") |
         ~Q(artigo__codigo_artigo="CITAPF") |
         ~Q(artigo__codigo_artigo="CITPAD1") |
         ~Q(artigo__tipo="CIT"))
    )

    if relevant_periods.exists():
        return True
    else:
        return False


@register.filter(name='filter_situacao_diaria_licenca_ferias')
def filter_situacao_diaria_licenca_ferias(pessoa, day):
    periodos = pessoa.pessoa_vinculada_situacao_diaria_individual.all()

    relevant_periods = periodos.filter(
        Q(data_hora_inicio__date__lte=day) & Q(data_hora_fim__date__gt=day) & Q(anulado=False) & Q(transitar=False) &
        (Q(artigo__codigo_artigo="FAAM") |
         Q(artigo__codigo_artigo="ACTM") |
         Q(artigo__codigo_artigo="FACM") |
         Q(artigo__codigo_artigo="FTSM") |
         Q(artigo__codigo_artigo="FAAC") |
         Q(artigo__codigo_artigo="FACC") |
         Q(artigo__codigo_artigo="FTSC"))
    )

    if relevant_periods.exists():
        return True
    else:
        return False


@register.filter(name='filter_situacao_diaria_cit_convalescenca_baixa_hospitalar')
def filter_situacao_diaria_cit_convalescenca_baixa_hospitalar(pessoa, day):
    periodos = pessoa.pessoa_vinculada_situacao_diaria_individual.all()

    relevant_periods = periodos.filter(
        Q(data_hora_inicio__date__lte=day) & Q(data_hora_fim__date__gt=day) & Q(anulado=False) & Q(transitar=False) &
        (Q(situacao_diaria__situacao="CIT") | Q(artigo__codigo_artigo="CITAPF") | Q(artigo__codigo_artigo="CITPAD1") | Q(artigo__tipo="CIT") | Q(situacao_diaria__codigo_situacao="CO02") | Q(situacao_diaria__codigo_situacao="BH01"))
    )

    if relevant_periods.exists():
        return True
    else:
        return False


@register.filter(name='filter_situacao_diaria_diligencia_fnd')
def filter_situacao_diaria_diligencia_fnd(pessoa, day):
    periodos = pessoa.pessoa_vinculada_situacao_diaria_individual.all()

    relevant_periods = periodos.filter(
        Q(data_hora_inicio__date__lte=day) & Q(data_hora_fim__date__gt=day) & Q(anulado=False) & Q(transitar=False) &
        Q(situacao_diaria__situacao="Diligência") & Q(situacao_diaria__tipo="FND")
    )

    if relevant_periods.exists():
        return True
    else:
        return False


@register.filter(name='filter_situacao_diaria_diligencia_guia_marcha')
def filter_situacao_diaria_diligencia_guia_marcha(pessoa, day):
    periodos = pessoa.pessoa_vinculada_situacao_diaria_individual.all()

    relevant_periods = periodos.filter(
        Q(data_hora_inicio__date__lte=day) &
        Q(data_hora_fim__date__gte=day) &
        (Q(situacao_diaria__situacao="Guia de Marcha") | Q(situacao_diaria__codigo_situacao="DL03") | Q(situacao_diaria__codigo_situacao="DL02")) &
        Q(anulado=False) &
        Q(transitar=False)
    )

    if relevant_periods.exists():
        return True
    else:
        return False


@register.filter(name='filter_situacao_diaria_ferias_fnd')
def filter_situacao_diaria_ferias_fnd(pessoa, day):
    periodos = pessoa.pessoa_vinculada_situacao_diaria_individual.all()

    relevant_periods = periodos.filter(
        Q(data_hora_inicio__date__lte=day) & Q(data_hora_fim__date__gt=day) & Q(anulado=False) & Q(transitar=False) &
        (Q(artigo__codigo_artigo="FMISS1") | Q(artigo__codigo_artigo="FMISS2"))
    )

    if relevant_periods.exists():
        return True
    else:
        return False


@register.filter
def get_saida_por_entidade(deposito, entidade):
    saidas = deposito.material.saidas_set.filter(requisicao__entidade_requisitante=entidade)
    quantidade_saida = sum(saida.quantidade_saida for saida in saidas)
    return quantidade_saida


@register.filter(name='contains_word')
def contains_word(value, word):
    if value is None:
        return False
    return word in value


@register.filter(name='first_9_digits')
def first_9_digits(value):
    return str(value)[:9]


@register.filter(name='last_2_digits')
def last_2_digits(value):
    return str(value)[-2:]


@register.filter(name='middle_10_digits')
def middle_10_digits(value):
    return str(value)[9:19]


@register.filter
def get_item(value, key):
    if value is None:
        return None

    # Se for dict normal
    if isinstance(value, dict):
        return value.get(key)

    # Para QueryDict ou outros objetos semelhantes
    try:
        return value.get(key)
    except Exception:
        return None


@register.filter
def get_totals_by_id(totals_dict, element_id):
    return totals_dict.get(element_id, {})


@register.filter
def sub(value, arg):
    return value - arg


@register.filter
def get(d, key):
    return d.get(key, None)


@register.filter
def to(start_year, end_year):
    """Retorna uma lista de anos entre o ano inicial (start_year) e o ano final (end_year)"""
    return range(start_year, end_year + 1)


@register.filter
def is_weekend(date):
    return date.weekday() in (5, 6)  # Sábado=5, Domingo=6


@register.filter
def is_holiday(date):
    return FeriadosGlobal.objects.filter(data=date).exists()


@register.filter
def get_dict_value(d, key):
    """
    Retorna o valor de um dicionário para a chave fornecida.
    Se a chave não existir, retorna None.
    """
    if isinstance(d, dict):
        return d.get(key, None)
    return None


@register.filter
def is_today(value, today):
    """
    Verifica se a data é igual ao dia de hoje.
    """
    return value == today


@register.filter
def dict_get(dictionary, key):
    """Retorna um valor de um dicionário pelo seu 'key'."""
    return dictionary.get(key, None)


@register.filter
def to(start, end):
    """Cria um range inclusivo de start a end."""
    return range(start, end + 1)


@register.filter
def grupo_hora_militar(value):
    """
    Converte um datetime no formato de grupo hora militar.
    Exemplo:
        2025-12-20 08:30 -> 200830DEC25
    """
    if not value:
        return ""

    try:
        # Abreviaturas padrão OTAN (podes trocar por português se quiseres)
        meses = MESES_MILITARES

        dia = value.day
        hora = value.hour
        minuto = value.minute
        mes_abrev = meses[value.month - 1]
        ano = str(value.year)[-2:]

        return f"{dia:02d}{hora:02d}{minuto:02d}{mes_abrev}{ano}"
    except Exception:
        return ""


@register.filter
def blocked_key(escala_id, indice):
    # garante “<escala_id>_<indice>”
    return f"{escala_id}_{indice}"


@register.filter
def map_attribute(lista, atributo):
    """
    Extrai um atributo de cada dict/obj dentro de uma lista.
    Exemplo:
    pessoas|map_attribute:"texto"  →  ['015... FONSECA', '023... MARIA', ...]
    """
    try:
        return [item.get(atributo) for item in lista]
    except Exception:
        return []


@register.filter
def form_field(form, field_name):
    if not form:
        return ''
    try:
        return form[field_name]
    except Exception:
        return ''


@register.filter
def attr(obj, name):
    if obj is None:
        return ''

    try:
        return getattr(obj, name)
    except AttributeError:
        try:
            return obj[name]
        except Exception:
            return ''
