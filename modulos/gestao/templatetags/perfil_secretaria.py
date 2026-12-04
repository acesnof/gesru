from django import template
from django.urls import reverse

from modulos.gestao.templates_secretarias import SECRETARIAS, dados_secretaria

register = template.Library()


@register.simple_tag(takes_context=True)
def secretaria_da_pagina(context):
    secretaria = context.get("secretaria")
    if secretaria:
        return secretaria
    request = context.get("request")
    if request:
        for area, (caminho, _, _) in SECRETARIAS.items():
            if request.path_info.startswith(f"/gestao/{caminho}/"):
                return dados_secretaria(area)
    return {}


@register.inclusion_tag("gestao/comum/pessoas/_submenu_perfil.html", takes_context=True)
def submenu_perfil_secretaria(context, utilizador):
    request = context.get("request")
    utilizador_id = getattr(utilizador, "pk", None)
    if request is None or not utilizador_id:
        return {}

    for area, (caminho, _, _) in SECRETARIAS.items():
        perfil = f"/gestao/{caminho}/pessoas_vinculadas/{utilizador_id}/"
        if request.path_info.startswith(f"{perfil}carreira/justica_disciplina/"):
            kwargs = {"pk": utilizador_id}
            return {"links": [
                {"url": reverse(f"{area}_pessoas_vinculadas_detalhe", kwargs=kwargs), "texto": "Detalhe"},
                {"url": reverse(f"{area}_carreira_justica_disciplina", kwargs=kwargs),
                 "texto": "Justi?a e Disciplina", "ativo": True},
            ]}
    return {}


@register.inclusion_tag("gestao/comum/pessoas/_card_perfil.html", takes_context=True)
def card_perfil_secretaria(context, utilizador):
    request = context.get("request")
    utilizador_id = getattr(utilizador, "pk", None)
    if request is None or not utilizador_id:
        return {}

    for area, (caminho, _, _) in SECRETARIAS.items():
        base = f"/gestao/{caminho}/"
        if request.path_info.startswith(base):
            break
    else:
        return {}

    perfil = f"{base}pessoas_vinculadas/{utilizador_id}/"
    situacoes = f"{base}{utilizador_id}/situacoes_diarias/individual/"
    percurso_local = request.path_info.removeprefix(base)
    contexto_de_gestao = (
        percurso_local.startswith(("gestao_efetivos/", "situacoes_diarias/"))
        and utilizador is not getattr(request, "user", None)
    )
    if not request.path_info.startswith((perfil, situacoes)) and not contexto_de_gestao:
        return {}

    pessoa = context.get("pessoa_vinculada")
    if getattr(pessoa, "user_id", None) != utilizador_id:
        pessoa = getattr(utilizador, "pessoa_vinculada", None)
    if pessoa is None:
        return {}

    identificacao = getattr(utilizador, "pessoa_vinculada_identificacao", None)
    colocacao = getattr(utilizador, "pessoa_vinculada_colocacao", None)
    foto = getattr(getattr(utilizador, "pessoa_vinculada_foto", None), "url_frontal", None)
    return {
        "perfil": perfil,
        "menu_pessoas": f"{base}pessoas_vinculadas/lista/",
        "nome": pessoa.nome or utilizador.username,
        "nim": utilizador.username,
        "posto": getattr(identificacao, "posto_extenso", ""),
        "subunidade": getattr(getattr(colocacao, "subunidade", None), "extenso", ""),
        "foto": foto,
        "situacoes": situacoes,
        "ficha_url": context.get("ficha_individual_url") or reverse(
            f"{area}_pessoa_ficha_individual", kwargs={"pk": pessoa.pk}
        ),
    }
