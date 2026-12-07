"""Anos disponíveis nas listas da aplicação (filtros, formulários e choices)."""
from django.utils import timezone

# Ano da implementação da aplicação.
ANO_INICIO_APLICACAO = 2019


def anos_aplicacao():
    """De 2019 até ao ano atual + 10, por ordem crescente (inteiros)."""
    return list(range(ANO_INICIO_APLICACAO, timezone.localdate().year + 11))


def anos_aplicacao_choices():
    """Os mesmos anos, como choices de texto: [('2019', '2019'), ...]."""
    return [(str(ano), str(ano)) for ano in anos_aplicacao()]
