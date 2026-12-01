from django.forms import ModelChoiceField
from django.shortcuts import render

from modulos.gestao.templates_secretarias import dados_secretaria


TITULOS = {
    "adicionar": "Adicionar situação diária",
    "autorizar_verificar": "Autorizar ou verificar situação",
    "editar": "Editar situação diária",
    "apagar": "Apagar situação diária",
}


def render_situacao_acao(request, template, context, *, area, individual=False, pasta=None, titulo=None, voltar_url=None):
    acao = template.rsplit("/", 1)[-1].split(".")[0]
    acao = next((nome for nome in TITULOS if acao == nome or acao.startswith(f"{nome}_")), acao)
    modal = request.headers.get("X-Situacao-Modal") == "1"
    base = "gestao/comum/situacoes_diarias/acoes/"
    pasta_template = base
    if individual and acao in {"adicionar", "editar"}:
        pasta_template = "gestao/comum/situacoes_diarias/gestao/individual/situacao/"
    mostrar_artigo = False
    if pasta is None and (acao == "editar" or individual and acao == "adicionar"):
        form = context["form"]
        artigo = form.fields.get("artigo")
        tem_artigo_configurado = acao == "editar" or "artigo" in form.declared_fields
        if isinstance(artigo, ModelChoiceField) and tem_artigo_configurado:
            opcoes = list(artigo.queryset.values_list(artigo.to_field_name or "pk", flat=True)[:2])
            mostrar_artigo = bool(opcoes)
            if len(opcoes) == 1 and not form.is_bound and (acao == "adicionar" or not form.initial.get("artigo")):
                form.initial["artigo"] = opcoes[0]
    secretaria = dados_secretaria(area)
    voltar = f"{secretaria['url']}situacoes_diarias/lista/"
    if individual:
        pessoa = context["user"]
        if not hasattr(pessoa, "pk"):
            pessoa = context["situacao"].user
        context = {**context, "user": pessoa}
        voltar = f"{secretaria['url']}{pessoa.pk}/situacoes_diarias/individual/lista/"
    return render(request, (pasta or pasta_template) + template, {
        **context,
        "secretaria": secretaria,
        "situacao_voltar_url": voltar_url or voltar,
        "situacao_individual": individual,
        "situacao_titulo": titulo or TITULOS[acao],
        "situacao_modal": modal,
        "mostrar_artigo": mostrar_artigo,
        "situacao_layout": base + ("_modal.html" if modal else "_pagina.html"),
    }, status=422 if modal and request.method == "POST" else 200)
