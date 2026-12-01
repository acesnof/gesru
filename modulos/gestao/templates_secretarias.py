from django.shortcuts import render


SECRETARIAS = {
    "em_secpes": ("em/secpes/pessoal", "SECÇÃO DE PESSOAL", "Pessoal"),
    "ccs": ("ccs/secretaria", "COMPANHIA DE COMANDO E SERVIÇOS", "CCS"),
    "compge": ("compge/secretaria", "COMPANHIA DE GUERRA ELETRÓNICA", "CompGE"),
    "btm": ("btm/secretaria", "BATALHÃO DE TRANSMISSÕES", "BTm"),
    "btm_ccs": ("btm/ccs/secretaria", "COMPANHIA DE COMANDO E SERVIÇOS", "CCS"),
    "btm_ctm": ("btm/ctm/secretaria", "COMPANHIA DE TRANSMISSÕES", "CTm"),
    "btm_ctmap": ("btm/ctmap/secretaria", "COMPANHIA DE TRANSMISSÕES DE APOIO", "CTmAp"),
}


def render_secretaria(request, template, context, *, area):
    contexto = {**context, "secretaria": dados_secretaria(area)}
    if template.startswith("gestao/comum/pessoas/edicao/"):
        if template.endswith(("colocacao_geral_editar.html", "colocacao_gmp_agps_editar.html")):
            prefixo = "compge" if area in {"ccs", "em_secpes"} and template.endswith("colocacao_geral_editar.html") else area
            form = contexto["form"]
            contexto["campos_colocacao_interna"] = [
                form[nome] for campo in ("cmd_seccmd", "pel1", "pel2", "pel3")
                if (nome := f"{prefixo}_{campo}") in form.fields
            ]
        if template.endswith("dados_biograficos_foto_editar.html"):
            for campo in contexto["form"].fields.values():
                campo.widget.template_name = "gestao/comum/pessoas/edicao/_widget_foto.html"
        contexto["fragmento_edicao"] = template
        template = (
            "gestao/comum/pessoas/edicao/_fragmento.html"
            if "/pessoas_vinculadas/" in request.path_info
            else "gestao/comum/pessoas/edicao/_pagina_administracao.html"
        )
    return render(request, template, contexto)


def dados_secretaria(area):
    caminho, titulo, sigla = SECRETARIAS[area]
    subunidade_btm = area.startswith("btm_")
    grupo_responsavel = (
        "EM SecPes Pessoal Sargento de Pessoal"
        if area == "em_secpes"
        else f"{'BTm ' if subunidade_btm else ''}{sigla} Adjunto do Comandante"
    )
    return {
        "url": f"/gestao/{caminho}/",
        "url_superior": f"/gestao/{caminho}/",
        "titulo": titulo,
        "sigla": sigla,
        "rota": area,
        "subunidade_btm": subunidade_btm,
        "grupo_responsavel": grupo_responsavel,
        "pesquisas_url": "/gestao/pesquisas/geral/" + (
            "" if area == "em_secpes" else f"{caminho.removesuffix('/secretaria')}/"
        ),
    }
