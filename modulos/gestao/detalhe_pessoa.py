"""Informação pessoal partilhada pelos detalhes dos perfis de gestão."""
from django.urls import reverse

from modulos.administracao.ficha_individual import contexto_ficha


def contexto_detalhe_pessoa(pessoa, utilizador, ficha_url_name):
    contexto = contexto_ficha(pessoa, utilizador, incluir_internos=True)
    secoes = []
    for secao in contexto['secoes']:
        blocos = [bloco for bloco in secao['blocos'] if bloco['registos']]
        if blocos:
            secoes.append({**secao, 'blocos': blocos})
    return {
        'detalhe_secoes': secoes,
        'ficha_individual_url': reverse(ficha_url_name, kwargs={'pk': pessoa.pk}),
    }
