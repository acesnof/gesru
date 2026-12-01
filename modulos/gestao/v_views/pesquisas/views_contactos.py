import secrets

from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from modulos.qop.models import PessoaVinculada
from modulos.administracao.models import PostosCategoriasCivisFiltros, CategoriasMilitares


CONTACTOS_RGPD_TOKEN_SESSION_KEY = "pesquisas_contactos_rgpd_token_unico"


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
    texto = " ".join(texto.split())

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
        "user__pessoa_vinculada_residencia__distrito",
        "user__pessoa_vinculada_residencia__concelho",
        "user__pessoa_vinculada_residencia__freguesia",
        "user__pessoa_vinculada_contactos",
        "user__pessoa_vinculada_contactos__emergencia_localidade",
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


def _texto_campo_contactos(valor):
    if valor in [None, ""]:
        return ""
    return str(valor).strip()


def _dados_contacto_pessoa(pessoa):
    user = pessoa.user
    identificacao = getattr(
        user,
        "pessoa_vinculada_identificacao",
        None,
    )
    carreira = getattr(
        user,
        "pessoa_vinculada_carreira_qualificacao",
        None,
    )
    colocacao = getattr(
        user,
        "pessoa_vinculada_colocacao",
        None,
    )
    residencia = getattr(
        user,
        "pessoa_vinculada_residencia",
        None,
    )
    contactos = getattr(
        user,
        "pessoa_vinculada_contactos",
        None,
    )

    posto = _texto_campo_contactos(
        getattr(
            getattr(identificacao, "posto_categoria_civil", None),
            "abreviatura",
            "",
        )
    )
    forma_prestacao = _texto_campo_contactos(
        getattr(
            getattr(identificacao, "forma_prestacao_servico", None),
            "abreviatura",
            "",
        )
    )
    arma_servico = _texto_campo_contactos(
        getattr(
            getattr(carreira, "arma_servico", None),
            "abreviatura",
            "",
        )
    )

    identificacao_partes = [posto]
    if forma_prestacao in {"RV", "RC"}:
        identificacao_partes.append(forma_prestacao)
    elif forma_prestacao == "QP" and arma_servico:
        identificacao_partes.append(arma_servico)
    if pessoa.nome:
        identificacao_partes.append(pessoa.nome_apelido_em_uso())
    identificacao_texto = " ".join(
        parte for parte in identificacao_partes if parte
    )

    subunidade = _texto_campo_contactos(
        getattr(
            getattr(colocacao, "subunidade", None),
            "abreviatura_interna",
            "",
        )
    )

    funcoes = []
    funcoes_manager = getattr(
        user,
        "pessoa_vinculada_impedimento_funcao_cargo",
        None,
    )
    if funcoes_manager is not None:
        for atribuicao in funcoes_manager.all():
            funcao = getattr(atribuicao, "funcao", None)
            nome_funcao = _texto_campo_contactos(
                getattr(funcao, "nome", "")
            )
            dependencia = _texto_campo_contactos(
                getattr(
                    getattr(funcao, "dependencia", None),
                    "nome",
                    "",
                )
            )
            descricao = " - ".join(
                valor for valor in [nome_funcao, dependencia] if valor
            )
            if descricao:
                funcoes.append(descricao)
    funcoes_texto = "\n".join(funcoes)

    codigo_postal = ""
    if residencia is not None:
        codigo_postal = _texto_campo_contactos(
            residencia.codigo_postal_formatado()
        )
    morada_partes = [
        _texto_campo_contactos(getattr(residencia, "morada", "")),
        codigo_postal,
        _texto_campo_contactos(
            getattr(residencia, "freguesia", "")
        ),
        _texto_campo_contactos(
            getattr(residencia, "concelho", "")
        ),
        _texto_campo_contactos(
            getattr(residencia, "distrito", "")
        ),
    ]
    morada_texto = "\n".join(
        parte for parte in morada_partes if parte
    )

    numero_telefone = _texto_campo_contactos(
        getattr(contactos, "numero_telefone", "")
    )
    numero_telemovel = _texto_campo_contactos(
        getattr(contactos, "numero_telemovel", "")
    )
    telefones = []
    if numero_telefone:
        telefones.append("Telefone: {}".format(numero_telefone))
    if numero_telemovel:
        telefones.append("Telemóvel: {}".format(numero_telemovel))
    telefones_texto = "\n".join(telefones)

    emergencia_codigo_postal = ""
    if contactos is not None:
        emergencia_codigo_postal = _texto_campo_contactos(
            contactos.emergencia_codigo_postal_formatado()
        )
    emergencia_nome = _texto_campo_contactos(
        getattr(contactos, "emergencia_nome_contatar", "")
    )
    emergencia_telefone = _texto_campo_contactos(
        getattr(contactos, "emergencia_numero_telefone", "")
    )
    emergencia_telemovel = _texto_campo_contactos(
        getattr(contactos, "emergencia_numero_telemovel", "")
    )
    emergencia_morada = _texto_campo_contactos(
        getattr(contactos, "emergencia_morada", "")
    )
    emergencia_localidade = _texto_campo_contactos(
        getattr(contactos, "emergencia_localidade", "")
    )
    emergencia_partes = []
    if emergencia_nome:
        emergencia_partes.append("Nome: {}".format(emergencia_nome))
    if emergencia_telefone:
        emergencia_partes.append(
            "Telefone: {}".format(emergencia_telefone)
        )
    if emergencia_telemovel:
        emergencia_partes.append(
            "Telemóvel: {}".format(emergencia_telemovel)
        )
    if emergencia_morada:
        emergencia_partes.append(
            "Morada: {}".format(emergencia_morada)
        )
    if emergencia_codigo_postal:
        emergencia_partes.append(
            "Código postal: {}".format(emergencia_codigo_postal)
        )
    if emergencia_localidade:
        emergencia_partes.append(
            "Localidade: {}".format(emergencia_localidade)
        )
    emergencia_texto = "\n".join(emergencia_partes)

    dados = {
        "nim": _texto_campo_contactos(user.username),
        "identificacao": identificacao_texto,
        "subunidade": subunidade,
        "funcoes": funcoes_texto,
        "morada": morada_texto,
        "telefone": telefones_texto,
        "email": _texto_campo_contactos(
            getattr(contactos, "email", "")
        ),
        "emergencia_nome": emergencia_nome,
        "emergencia_telefone": emergencia_telefone,
        "emergencia_telemovel": emergencia_telemovel,
        "emergencia_morada": emergencia_morada,
        "emergencia_codigo_postal": emergencia_codigo_postal,
        "emergencia_localidade": emergencia_localidade,
        "contacto_emergencia": emergencia_texto,
    }
    dados["pesquisa"] = _normalizar_texto_contactos(
        " ".join([
            _texto_campo_contactos(pessoa.nome),
            *dados.values(),
        ])
    )
    return dados


def _preparar_pessoas_contactos(pessoas_vinculadas):
    pessoas = list(pessoas_vinculadas)
    for pessoa in pessoas:
        pessoa.contactos_dados = _dados_contacto_pessoa(pessoa)
    return pessoas


def _filtrar_pessoas_contactos(pessoas_vinculadas, pesquisa):
    termo = _normalizar_texto_contactos(pesquisa)
    if not termo:
        return pessoas_vinculadas
    return [
        pessoa
        for pessoa in pessoas_vinculadas
        if termo in pessoa.contactos_dados["pesquisa"]
    ]


def _valor_excel_contactos(valor):
    texto = _texto_campo_contactos(valor)
    if texto.startswith(("=", "+", "-", "@")):
        return "'{}".format(texto)
    return texto


@login_required(login_url="/login/")
@never_cache
def pesquisas_contactos(request):
    origem_unidade = request.GET.get("origem") == "unidade"
    if (
        request.method == "POST"
        and request.POST.get("rgpd_aceite") == "sim"
    ):
        token_rgpd = secrets.token_urlsafe(32)
        request.session[CONTACTOS_RGPD_TOKEN_SESSION_KEY] = token_rgpd
        return redirect(
            "{}?acesso_rgpd={}{}".format(
                reverse("pesquisas_contactos"),
                token_rgpd,
                "&origem=unidade" if origem_unidade else "",
            )
        )

    token_rgpd_pedido = request.GET.get("acesso_rgpd", "")
    token_rgpd_sessao = request.session.pop(
        CONTACTOS_RGPD_TOKEN_SESSION_KEY,
        "",
    )
    acesso_rgpd_autorizado = (
        bool(token_rgpd_pedido)
        and bool(token_rgpd_sessao)
        and secrets.compare_digest(
            token_rgpd_pedido,
            token_rgpd_sessao,
        )
    )

    if not acesso_rgpd_autorizado:
        return render(
            request,
            "gestao/pesquisas/contactos/confirmar_rgpd.html",
            {"origem_unidade": origem_unidade},
        )

    pessoas_vinculadas = _preparar_pessoas_contactos(
        _contactos_queryset_base()
    )
    context = {
        "pessoas_vinculadas": pessoas_vinculadas,
        "limpar_token_rgpd": True,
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


@login_required(login_url="/login/")
def pesquisas_contactos_exportar_excel(request):
    pessoas_vinculadas = _preparar_pessoas_contactos(
        _contactos_queryset_base()
    )
    pessoas_vinculadas = _filtrar_pessoas_contactos(
        pessoas_vinculadas,
        request.GET.get("q", ""),
    )

    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "Contactos"

    cabecalhos = [
        "NIM",
        "Identificação",
        "Subunidade",
        "Impedimento/Função/Cargo",
        "Morada",
        "Telefone",
        "Email",
        "Contacto Emergência",
    ]
    worksheet.append(cabecalhos)

    preenchimento_cabecalho = PatternFill(
        fill_type="solid",
        fgColor="2F4050",
    )
    preenchimento_emergencia = PatternFill(
        fill_type="solid",
        fgColor="ED5565",
    )
    for indice, celula in enumerate(worksheet[1], start=1):
        celula.fill = (
            preenchimento_emergencia
            if indice == len(cabecalhos)
            else preenchimento_cabecalho
        )
        celula.font = Font(color="FFFFFF", bold=True)
        celula.alignment = Alignment(
            horizontal="center",
            vertical="center",
        )

    for pessoa in pessoas_vinculadas:
        dados = pessoa.contactos_dados
        worksheet.append([
            _valor_excel_contactos(dados["nim"]),
            _valor_excel_contactos(dados["identificacao"]),
            _valor_excel_contactos(dados["subunidade"]),
            _valor_excel_contactos(dados["funcoes"]),
            _valor_excel_contactos(dados["morada"]),
            _valor_excel_contactos(dados["telefone"]),
            _valor_excel_contactos(dados["email"]),
            _valor_excel_contactos(dados["contacto_emergencia"]),
        ])

    for linha in worksheet.iter_rows(min_row=2):
        for celula in linha:
            celula.alignment = Alignment(
                vertical="top",
                wrap_text=True,
            )

    larguras = [14, 30, 18, 40, 42, 25, 30, 52]
    for indice, largura in enumerate(larguras, start=1):
        worksheet.column_dimensions[
            get_column_letter(indice)
        ].width = largura

    worksheet.freeze_panes = "A2"
    worksheet.sheet_view.showGridLines = False
    worksheet.page_setup.orientation = "landscape"
    worksheet.page_setup.fitToWidth = 1
    worksheet.sheet_properties.pageSetUpPr.fitToPage = True

    response = HttpResponse(
        content_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )
    )
    response["Content-Disposition"] = (
        'attachment; filename="contactos_filtrados.xlsx"'
    )
    workbook.save(response)
    return response
