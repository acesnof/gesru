from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q
from django.shortcuts import render

from modulos.gestao.decorators import admin_pesquisas_contactos
from modulos.qop.models import PessoaVinculada
from modulos.administracao.models import PostosCategoriasCivisFiltros, CategoriasMilitares


def _normalizar_texto_contactos(valor):
    """
    Normaliza texto para comparação:
    - remove espaços;
    - coloca em minúsculas;
    - remove acentuação.

    Isto permite comparar:
    Praças / Pracas
    Sargentos / Sarg
    Oficiais / Oficial
    """
    import unicodedata

    if valor in [None, ""]:
        return ""

    texto = str(valor).strip().lower()
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(caracter for caracter in texto if not unicodedata.combining(caracter))

    return texto


def _contactos_queryset_base():
    """
    Queryset base usado na lista normal e na impressão.
    """

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        )
        &
        (
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")
        )
    )

    pessoas_vinculadas = pessoas_vinculadas.select_related(
        "user",
        "user__pessoa_vinculada",
        "user__pessoa_vinculada_foto",
        "user__pessoa_vinculada_identificacao",
        "user__pessoa_vinculada_identificacao__posto_categoria_civil",
        "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
        "user__pessoa_vinculada_identificacao__situacao_atual",
        "user__pessoa_vinculada_carreira_qualificacao",
        "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
        "user__pessoa_vinculada_colocacao",
        "user__pessoa_vinculada_colocacao__subunidade",
        "user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao",
        "user__pessoa_vinculada_residencia",
        "user__pessoa_vinculada_contactos",
    ).prefetch_related(
        "user__pessoa_vinculada_impedimento_funcao_cargo",
        "user__pessoa_vinculada_impedimento_funcao_cargo__funcao",
        "user__pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia",
    ).order_by(
        "user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem",
        "nome"
    )

    return pessoas_vinculadas


def _obter_key_categoria_militar_contactos(categoria):
    """
    Devolve a key interna com base no model CategoriasMilitares.

    Categorias válidas:
    - Oficiais
    - Sargentos
    - Praças

    Tudo o que não estiver ligado a uma destas categorias entra em Civis.
    """

    texto = " ".join([
        _normalizar_texto_contactos(getattr(categoria, "extenso", "")),
        _normalizar_texto_contactos(getattr(categoria, "abreviatura", "")),
    ])

    if "oficial" in texto or "oficiais" in texto:
        return "oficiais"

    if "sargento" in texto or "sargentos" in texto:
        return "sargentos"

    if "praca" in texto or "pracas" in texto:
        return "pracas"

    return ""


def _grupos_postos_para_filtros(request):
    """
    Cria os grupos de postos/categorias para filtros.

    Regras:
    1. Só aparecem postos escolhidos no model PostosCategoriasCivisFiltros.
    2. A divisão Oficiais/Sargentos/Praças vem do model CategoriasMilitares.
    3. Quem não estiver ligado a Oficiais/Sargentos/Praças entra em Civis.
    4. Não existe grupo Outros.
    """

    grupos_postos_dict = {
        "oficiais": {
            "key": "oficiais",
            "titulo": "Oficiais",
            "classe": "contactos-grupo-oficiais",
            "postos": [],
        },
        "sargentos": {
            "key": "sargentos",
            "titulo": "Sargentos",
            "classe": "contactos-grupo-sargentos",
            "postos": [],
        },
        "pracas": {
            "key": "pracas",
            "titulo": "Praças",
            "classe": "contactos-grupo-pracas",
            "postos": [],
        },
        "civis": {
            "key": "civis",
            "titulo": "Civis",
            "classe": "contactos-grupo-civis",
            "postos": [],
        },
    }

    postos_filtro_config = PostosCategoriasCivisFiltros.objects.first()

    if postos_filtro_config:
        postos_visiveis = (
            postos_filtro_config.postos_categorias_civis
            .filter(abreviatura__isnull=False)
            .exclude(abreviatura="")
            .order_by("ordem", "id")
        )
    else:
        postos_visiveis = []

    mapa_posto_para_grupo = {}

    categorias_militares = (
        CategoriasMilitares.objects
        .prefetch_related("postos_categorias_civis")
        .order_by("ordem", "id")
    )

    for categoria in categorias_militares:
        grupo_key = _obter_key_categoria_militar_contactos(categoria)

        if grupo_key not in ["oficiais", "sargentos", "pracas"]:
            continue

        for posto_categoria_civil in categoria.postos_categorias_civis.all():
            mapa_posto_para_grupo[posto_categoria_civil.id] = grupo_key

    for posto in postos_visiveis:
        abreviatura = (posto.abreviatura or "").strip()

        if not abreviatura:
            continue

        grupo_key = mapa_posto_para_grupo.get(posto.id, "civis")

        if grupo_key not in ["oficiais", "sargentos", "pracas"]:
            grupo_key = "civis"

        param = "posto_{}".format(posto.id)

        grupos_postos_dict[grupo_key]["postos"].append({
            "id": posto.id,
            "param": param,
            "abreviatura": abreviatura,
            "ordem": posto.ordem,
            "selecionado": request.GET.get(param) == str(posto.id),
        })

    grupos_postos = []

    for key in ["oficiais", "sargentos", "pracas", "civis"]:
        if grupos_postos_dict[key]["postos"]:
            grupos_postos.append(grupos_postos_dict[key])

    return grupos_postos


def _subunidades_para_filtros(request):
    """
    Filtros por subunidade.

    Atenção:
    - CCS é diferente de CCS/BTm.
    - Na BD, CCS/BTm corresponde a BTm/CCS.
    """

    return [
        {
            "param": "sub_ccs",
            "valor": "CCS",
            "label": "CCS",
            "selecionado": request.GET.get("sub_ccs") == "CCS",
        },
        {
            "param": "sub_compge",
            "valor": "CompGE",
            "label": "CompGE",
            "selecionado": request.GET.get("sub_compge") == "CompGE",
        },
        {
            "param": "sub_btm_ccs",
            "valor": "BTm/CCS",
            "label": "CCS/BTm",
            "selecionado": request.GET.get("sub_btm_ccs") == "BTm/CCS",
        },
        {
            "param": "sub_btm_ctm",
            "valor": "BTm/CTm",
            "label": "CTm/BTm",
            "selecionado": request.GET.get("sub_btm_ctm") == "BTm/CTm",
        },
        {
            "param": "sub_btm_ctmap",
            "valor": "BTm/CTmAp",
            "label": "CTmAp/BTm",
            "selecionado": request.GET.get("sub_btm_ctmap") == "BTm/CTmAp",
        },
    ]


def _filtrar_por_postos(request, pessoas_vinculadas):
    postos_ids = []

    for key, value in request.GET.items():
        if key.startswith("posto_") and value:
            try:
                postos_ids.append(int(value))
            except ValueError:
                pass

    if postos_ids:
        pessoas_vinculadas = pessoas_vinculadas.filter(
            user__pessoa_vinculada_identificacao__posto_categoria_civil_id__in=postos_ids
        )

    return pessoas_vinculadas


def _filtrar_por_subunidades(request, pessoas_vinculadas):
    subunidades = []

    for sub in _subunidades_para_filtros(request):
        if request.GET.get(sub["param"]) == sub["valor"]:
            subunidades.append(sub["valor"])

    if subunidades:
        pessoas_vinculadas = pessoas_vinculadas.filter(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=subunidades
        )

    return pessoas_vinculadas


@login_required(login_url="/login/")
def pesquisas_contactos(request):
    pessoas_vinculadas = _contactos_queryset_base()
    context = {
        "pessoas_vinculadas": pessoas_vinculadas,
    }

    return render(request, "gestao/pesquisas/contactos/lista.html", context)


@login_required(login_url="/login/")
def pesquisas_contactos_imprimir(request):
    pessoas_vinculadas = _contactos_queryset_base()

    pessoas_vinculadas = _filtrar_por_postos(request, pessoas_vinculadas)
    pessoas_vinculadas = _filtrar_por_subunidades(request, pessoas_vinculadas)

    context = {
        "pessoas_vinculadas": pessoas_vinculadas,
        "grupos_postos": _grupos_postos_para_filtros(request),
        "subunidades": _subunidades_para_filtros(request),
        "total_pessoas": pessoas_vinculadas.count(),
    }

    return render(request, "gestao/pesquisas/contactos/imprimir.html", context)