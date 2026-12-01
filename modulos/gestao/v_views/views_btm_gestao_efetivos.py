from datetime import datetime

from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q, Value
from django.db.models import CharField as DBCharField
from django.db.models.functions import Concat
from django.shortcuts import render
from django.utils import timezone
from django.utils.html import strip_tags

from modulos.administracao.models import FeriadosGlobal
from modulos.permissoes import admin_btm_adj_cmdt, admin_btm_secretaria
from modulos.pessoas.vinculadas.models import (
    PessoaVinculada,
    PessoaVinculadaCarreiraCursos,
    PessoaVinculadaImpedimentoFuncaoCargo,
    PessoaVinculadaSituacaoDiariaIndividual,
    Cursos,
    Generos,
)


# =============================================================================
# CONFIGURAÇÃO DO MÓDULO
# =============================================================================
# ALTERA SÓ ESTA CHAVE PARA REAPROVEITAR O FICHEIRO:
#
# "btm"        -> /gestao/btm/secretaria/
# "btm_ccs"    -> /gestao/btm/ccs/secretaria/
# "btm_ctm"    -> /gestao/btm/ctm/secretaria/
# "btm_ctmap"  -> /gestao/btm/ctmap/secretaria/

MODULO_GESTAO_EFETIVOS = "btm"


GESTAO_EFETIVOS_CONFIG = {
    "btm": {
        "titulo_topo": "BATALHÃO DE TRANSMISSÕES",
        "base_url_gestao": "/gestao/btm/secretaria",
        "subunidades": ["BTm/CCS", "BTm/CTm", "BTm/CTmAp"],
        "barra_lateral_ativo_template": "barra_lateral/btm/ativo_secretaria_gestao_efetivos.html",
        "barra_lateral_template": "gestao/comum/barra_lateral.html",
        "url_lista_name": "btm_secretaria_gestao_efetivos_previsao_efetivo_lista",
        "breadcrumbs": [
            {"label": "Início", "url": "/inicio/"},
            {"label": "BTm", "url": "/gestao/btm/secretaria/"},
            {"label": "Secretaria", "url": "/gestao/btm/secretaria/"},
            {"label": "Gestão de Efetivos", "url": "/gestao/btm/secretaria/gestao_efetivos/"},
            {"label": "Gestão de Efetivos", "url": None},
        ],
    },

    "btm_ccs": {
        "titulo_topo": "COMPANHIA DE COMANDO E SERVIÇOS DO BATALHÃO DE TRANSMISSÕES",
        "base_url_gestao": "/gestao/btm/ccs/secretaria",
        "subunidades": ["BTm/CCS"],
        "barra_lateral_ativo_template": "barra_lateral/btm/ativo_btm_ccs_gestao_efetivos.html",
        "barra_lateral_template": "gestao/comum/barra_lateral.html",
        "url_lista_name": "btm_ccs_secretaria_gestao_efetivos_previsao_efetivo_lista",
        "breadcrumbs": [
            {"label": "Início", "url": "/inicio/"},
            {"label": "BTm", "url": "/gestao/btm/secretaria/"},
            {"label": "CCS", "url": "/gestao/btm/ccs/secretaria/"},
            {"label": "Secretaria", "url": "/gestao/btm/ccs/secretaria/"},
            {"label": "Gestão de Efetivos", "url": "/gestao/btm/ccs/secretaria/gestao_efetivos/"},
            {"label": "Gestão de Efetivos", "url": None},
        ],
    },

    "btm_ctm": {
        "titulo_topo": "COMPANHIA DE TRANSMISSÕES",
        "base_url_gestao": "/gestao/btm/ctm/secretaria",
        "subunidades": ["BTm/CTm"],
        "barra_lateral_ativo_template": "barra_lateral/btm/ativo_btm_ctm_gestao_efetivos.html",
        "barra_lateral_template": "gestao/comum/barra_lateral.html",
        "url_lista_name": "btm_ctm_secretaria_gestao_efetivos_previsao_efetivo_lista",
        "breadcrumbs": [
            {"label": "Início", "url": "/inicio/"},
            {"label": "BTm", "url": "/gestao/btm/secretaria/"},
            {"label": "CTm", "url": "/gestao/btm/ctm/secretaria/"},
            {"label": "Secretaria", "url": "/gestao/btm/ctm/secretaria/"},
            {"label": "Gestão de Efetivos", "url": "/gestao/btm/ctm/secretaria/gestao_efetivos/"},
            {"label": "Gestão de Efetivos", "url": None},
        ],
    },

    "btm_ctmap": {
        "titulo_topo": "COMPANHIA DE TRANSMISSÕES DE APOIO",
        "base_url_gestao": "/gestao/btm/ctmap/secretaria",
        "subunidades": ["BTm/CTmAp"],
        "barra_lateral_ativo_template": "barra_lateral/btm/ativo_btm_ctmap_gestao_efetivos.html",
        "barra_lateral_template": "gestao/comum/barra_lateral.html",
        "url_lista_name": "btm_ctmap_secretaria_gestao_efetivos_previsao_efetivo_lista",
        "breadcrumbs": [
            {"label": "Início", "url": "/inicio/"},
            {"label": "BTm", "url": "/gestao/btm/secretaria/"},
            {"label": "CTmAp", "url": "/gestao/btm/ctmap/secretaria/"},
            {"label": "Secretaria", "url": "/gestao/btm/ctmap/secretaria/"},
            {"label": "Gestão de Efetivos", "url": "/gestao/btm/ctmap/secretaria/gestao_efetivos/"},
            {"label": "Gestão de Efetivos", "url": None},
        ],
    },
}


def _get_config_modulo():
    return GESTAO_EFETIVOS_CONFIG.get(
        MODULO_GESTAO_EFETIVOS,
        GESTAO_EFETIVOS_CONFIG["btm"]
    )


def _parse_data_hora_previsao(valor):
    if valor:
        try:
            data_hora = datetime.strptime(valor, "%d/%m/%Y %H:%M")
        except ValueError:
            data_hora = timezone.localtime().replace(second=0, microsecond=0)
    else:
        data_hora = timezone.localtime().replace(second=0, microsecond=0)

    if timezone.is_naive(data_hora):
        data_hora = timezone.make_aware(data_hora, timezone.get_current_timezone())

    return data_hora


def _get_modo_previsao(valor):
    valor = (valor or "presentes").strip().lower()
    return "nao_presentes" if valor == "nao_presentes" else "presentes"


def _get_ids_cursos_filtrados(request):
    ids = request.GET.getlist("cursos")
    ids_validos = []

    for valor in ids:
        try:
            ids_validos.append(int(valor))
        except (TypeError, ValueError):
            continue

    return ids_validos


def _get_genero_filtrado(request):
    valor = request.GET.get("genero")

    if not valor:
        return None

    try:
        return int(valor)
    except (TypeError, ValueError):
        return None


def _get_pessoas_previsao_efetivo(
        data_hora_ref,
        modo="presentes",
        cursos_ids=None,
        genero_id=None,
        subunidades=None
):
    modo = _get_modo_previsao(modo)
    cursos_ids = cursos_ids or []
    subunidades = subunidades or []

    pessoas = (
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False),
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões"),
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=[
                "Ativo",
                "Adido",
                "Adido Permanente",
                "Soldado Recruta",
            ])
        )
        .select_related(
            "user",
            "genero",
            "user__pessoa_vinculada_foto",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "user__pessoa_vinculada_identificacao__situacao_atual",
            "user__pessoa_vinculada_identificacao__categoria_militar",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
            "user__pessoa_vinculada_carreira_qualificacao",
            "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
            "user__pessoa_vinculada_carreira_qualificacao__area_funcional",
            "user__pessoa_vinculada_carreira_qualificacao__qualificacao_oficial_qp",
            "user__pessoa_vinculada_carreira_qualificacao__qualificacao_sargento_qp",
            "user__pessoa_vinculada_carreira_qualificacao__qualificacao_praca_qp",
            "user__pessoa_vinculada_carreira_qualificacao__qualificacao_oficial_rc_rv",
            "user__pessoa_vinculada_carreira_qualificacao__qualificacao_sargento_rc_rv",
            "user__pessoa_vinculada_carreira_qualificacao__qualificacao_praca_rc_rv",
        )
        .distinct()
    )

    if subunidades:
        pessoas = pessoas.filter(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=subunidades
        )

    if genero_id:
        pessoas = pessoas.filter(genero_id=genero_id)

    if cursos_ids:
        user_ids_com_curso = set(
            PessoaVinculadaCarreiraCursos.objects
            .filter(curso_id__in=cursos_ids)
            .values_list("user_id", flat=True)
        )
        pessoas = pessoas.filter(user_id__in=user_ids_com_curso)

    pessoas_info = []

    for pessoa in pessoas:
        user = pessoa.user

        identificacao = getattr(user, "pessoa_vinculada_identificacao", None)
        colocacao = getattr(user, "pessoa_vinculada_colocacao", None)
        foto_obj = getattr(user, "pessoa_vinculada_foto", None)

        posto_obj = getattr(identificacao, "posto_categoria_civil", None)
        posto_abrev = getattr(identificacao, "posto_abreviatura", "") or ""
        posto_ordem = getattr(posto_obj, "ordem", None)

        fps_obj = getattr(identificacao, "forma_prestacao_servico", None)
        fps_abrev = getattr(fps_obj, "abreviatura", "") or ""
        fps_ordem = getattr(fps_obj, "ordem", None)

        subun_obj = getattr(colocacao, "subunidade", None)
        subun_abrev = getattr(subun_obj, "abreviatura", "") or ""
        subun_ordem = getattr(subun_obj, "ordem", None)

        situacao_atual = getattr(
            getattr(identificacao, "situacao_atual", None),
            "situacao_atual",
            ""
        ) or ""

        situacoes_ativas = list(
            PessoaVinculadaSituacaoDiariaIndividual.objects
            .filter(
                user=user,
                data_hora_inicio__lte=data_hora_ref,
                data_hora_fim__gte=data_hora_ref,
                anulado=False
            )
            .select_related("situacao_diaria")
            .order_by("-situacao_diaria__presente", "-data_hora_inicio", "-id")
        )

        situacao_diaria = situacoes_ativas[0] if situacoes_ativas else None

        esta_presente = False

        if situacao_diaria is None:
            esta_presente = True
        elif situacao_diaria.situacao_diaria and situacao_diaria.situacao_diaria.presente:
            esta_presente = True

        if modo == "presentes" and not esta_presente:
            continue

        if modo == "nao_presentes" and esta_presente:
            continue

        carreira_qualificacao = getattr(user, "pessoa_vinculada_carreira_qualificacao", None)

        arma_servico_abrev = ""
        arma_servico_ordem = None
        qualificacao_str = ""

        categoria_militar = getattr(
            getattr(identificacao, "categoria_militar", None),
            "extenso",
            ""
        ) or ""

        forma_servico = fps_abrev

        if carreira_qualificacao:
            if forma_servico == "QP":
                arma = carreira_qualificacao.arma_servico
                if arma:
                    arma_servico_abrev = arma.abreviatura or ""
                    arma_servico_ordem = arma.ordem
            else:
                area = carreira_qualificacao.area_funcional
                if area:
                    arma_servico_abrev = area.abreviatura or ""
                    arma_servico_ordem = area.ordem

            if forma_servico == "QP":
                if categoria_militar == "Oficial":
                    qualificacao_str = getattr(
                        carreira_qualificacao.qualificacao_oficial_qp,
                        "abreviatura",
                        ""
                    ) or ""
                elif categoria_militar == "Sargento":
                    qualificacao_str = getattr(
                        carreira_qualificacao.qualificacao_sargento_qp,
                        "abreviatura",
                        ""
                    ) or ""
                elif categoria_militar == "Praça":
                    qualificacao_str = getattr(
                        carreira_qualificacao.qualificacao_praca_qp,
                        "abreviatura",
                        ""
                    ) or ""

            elif forma_servico in ["RCE", "RC", "RV"]:
                if categoria_militar == "Oficial":
                    qualificacao_str = getattr(
                        carreira_qualificacao.qualificacao_oficial_rc_rv,
                        "abreviatura",
                        ""
                    ) or ""
                elif categoria_militar == "Sargento":
                    qualificacao_str = getattr(
                        carreira_qualificacao.qualificacao_sargento_rc_rv,
                        "abreviatura",
                        ""
                    ) or ""
                elif categoria_militar == "Praça":
                    qualificacao_str = getattr(
                        carreira_qualificacao.qualificacao_praca_rc_rv,
                        "abreviatura",
                        ""
                    ) or ""

        funcoes_qs = (
            PessoaVinculadaImpedimentoFuncaoCargo.objects
            .filter(user=user, funcao__isnull=False)
            .select_related("funcao__dependencia")
            .order_by("funcao__ordem")
        )

        funcoes_html = funcoes_qs.annotate(
            funcao_dependencia=Concat(
                Value("<strong>"),
                "funcao__nome",
                Value("</strong> - "),
                "funcao__dependencia__nome",
                output_field=DBCharField()
            )
        ).values_list("funcao_dependencia", flat=True)

        funcoes_html = list(funcoes_html)
        funcoes_listadas = "<br> ".join(funcoes_html) if funcoes_html else ""

        primeira_funcao = funcoes_qs.first()
        funcao_ordem = primeira_funcao.funcao.ordem if primeira_funcao and primeira_funcao.funcao else None

        pessoas_info.append({
            "foto": getattr(foto_obj, "foto", None),
            "id": user.id,
            "nim": user.username,
            "posto": posto_abrev,
            "posto_ordem": posto_ordem,
            "nome": pessoa.nome,
            "fps": fps_abrev,
            "fps_ordem": fps_ordem,
            "subun": subun_abrev,
            "subun_ordem": subun_ordem,
            "situacao_atual": situacao_atual,
            "situacao_diaria": situacao_diaria,
            "user": user,
            "funcoes": funcoes_listadas,
            "funcoes_plain": [strip_tags(f) for f in funcoes_html],
            "funcao_ordem": funcao_ordem,
            "arma_servico": arma_servico_abrev,
            "arma_servico_ordem": arma_servico_ordem,
            "qualificacao": qualificacao_str,
            "esta_presente": esta_presente,
        })

    pessoas_info.sort(
        key=lambda p: (
            p["subun_ordem"] if p["subun_ordem"] is not None else 9999,
            p["posto_ordem"] if p["posto_ordem"] is not None else 9999,
            p["nome"] or "",
        )
    )

    return pessoas_info


# =============================================================================
# HELPERS DE CONFIGURAÇÃO
# =============================================================================

def _get_base_url():
    return _get_config_modulo()["base_url_gestao"].rstrip("/")


def _get_config_dashboard_modulo():
    config = _get_config_modulo()
    base_url = _get_base_url()

    return {
        "titulo_topo": config["titulo_topo"],
        "barra_lateral_ativo_template": config["barra_lateral_ativo_template"],
        "barra_lateral_template": config["barra_lateral_template"],
        "breadcrumbs": config["breadcrumbs"],

        "seccoes_dashboard": [
            {
                "titulo": "Gestão de Efetivos",
                "icone": "fas fa-users",
                "botoes": [
                    {
                        "titulo": "Lista Pessoal",
                        "url": f"{base_url}/pessoas_vinculadas/lista/",
                        "icone": "fas fa-id-badge",
                        "tile": "tile-1",
                    },
                    {
                        "titulo": "Previsão do Efetivo",
                        "url": f"{base_url}/gestao_efetivos/previsao_efetivo/",
                        "icone": "fas fa-user-clock",
                        "tile": "tile-2",
                    },
                    {
                        "titulo": "Impedimentos / Funções / Cargos",
                        "url": f"{base_url}/gestao_efetivos/impedimentos/",
                        "icone": "fas fa-user-shield",
                        "tile": "tile-3",
                    },
                    {
                        "titulo": "Gestão Contratual",
                        "url": f"{base_url}/gestao_efetivos/gestao_contratual/",
                        "icone": "fas fa-file-contract",
                        "tile": "tile-4",
                    },
                    {
                        "titulo": "Provas de Aptidão Física",
                        "url": f"{base_url}/gestao_efetivos/paf/",
                        "icone": "fas fa-running",
                        "tile": "tile-5",
                    },
                ],
            },
        ],
    }


# =============================================================================
# PÁGINA PRINCIPAL - GESTÃO DE EFETIVOS
# =============================================================================

@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url="/acesso_negado/")
def btm_secretaria_gestao_efetivos(request):
    context = _get_config_dashboard_modulo()

    return render(
        request,
        "gestao/comum/gestao_efetivos/index.html",
        context
    )


# =============================================================================
# PREVISÃO DO EFETIVO
# =============================================================================

@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url="/acesso_negado/")
def btm_secretaria_gestao_efetivos_previsao_efetivo(request):
    config = _get_config_modulo()

    data_hora_ref = timezone.localtime().replace(second=0, microsecond=0)
    modo = _get_modo_previsao(request.GET.get("modo"))

    feriados_anuais = FeriadosGlobal.objects.filter(
        data__year=data_hora_ref.year
    ).order_by("data")

    lista_generos = Generos.objects.all().order_by("id")
    lista_cursos = Cursos.objects.all().order_by("nome")

    context = {
        "data_hora_ref": data_hora_ref,
        "feriados_anuais": feriados_anuais,
        "modo_previsao": modo,
        "lista_generos": lista_generos,
        "lista_cursos": lista_cursos,

        "titulo_topo": config["titulo_topo"],
        "breadcrumbs": config["breadcrumbs"],
        "barra_lateral_ativo_template": config["barra_lateral_ativo_template"],
        "barra_lateral_template": config["barra_lateral_template"],
        "url_lista_name": config["url_lista_name"],
        "base_url_gestao": config["base_url_gestao"],
    }

    return render(
        request,
        "gestao/comum/gestao_efetivos/previsao_efetivo/index.html",
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url="/acesso_negado/")
def btm_secretaria_gestao_efetivos_previsao_efetivo_lista(request):
    config = _get_config_modulo()

    data_hora_ref = _parse_data_hora_previsao(request.GET.get("data_hora"))
    modo = _get_modo_previsao(request.GET.get("modo"))
    cursos_ids = _get_ids_cursos_filtrados(request)
    genero_id = _get_genero_filtrado(request)

    pessoas_info = _get_pessoas_previsao_efetivo(
        data_hora_ref=data_hora_ref,
        modo=modo,
        cursos_ids=cursos_ids,
        genero_id=genero_id,
        subunidades=config["subunidades"],
    )

    context = {
        "pessoas_info": pessoas_info,
        "colunas_filtro": range(10),
        "data_hora_ref": data_hora_ref,
        "modo_previsao": modo,
        "base_url_gestao": config["base_url_gestao"],
    }

    return render(
        request,
        "gestao/comum/gestao_efetivos/previsao_efetivo/partials/lista.html",
        context
    )

# =============================================================================
# MATERIAL ATRIBUÍDO (BTm: BTm/CCS, BTm/CTm e BTm/CTmAp) - lógica comum em views_btm_ccs_gestao_efetivos
# =============================================================================

def _config_material_btm():
    from modulos.gestao.v_views.views_btm_ccs_gestao_efetivos import GESTAO_EFETIVOS_CONFIG as CONFIG_MATERIAL
    return CONFIG_MATERIAL["btm"]


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url="/acesso_negado/")
def btm_secretaria_material_atribuido(request):
    from modulos.gestao.v_views.views_btm_ccs_gestao_efetivos import material_atribuido_lista
    return material_atribuido_lista(request, _config_material_btm())


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url="/acesso_negado/")
def btm_secretaria_material_atribuido_adicionar(request, pk=None):
    from modulos.gestao.v_views.views_btm_ccs_gestao_efetivos import material_atribuido_adicionar
    return material_atribuido_adicionar(request, _config_material_btm(), pk)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url="/acesso_negado/")
def btm_secretaria_material_atribuido_editar(request, pk=None, pkk=None):
    from modulos.gestao.v_views.views_btm_ccs_gestao_efetivos import material_atribuido_editar
    return material_atribuido_editar(request, _config_material_btm(), pk, pkk)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url="/acesso_negado/")
def btm_secretaria_material_atribuido_apagar(request, pk=None, pkk=None):
    from modulos.gestao.v_views.views_btm_ccs_gestao_efetivos import material_atribuido_apagar
    return material_atribuido_apagar(request, _config_material_btm(), pk, pkk)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_secretaria, login_url="/acesso_negado/")
def btm_secretaria_material_atribuido_exportar_xls(request):
    from modulos.gestao.v_views.views_btm_ccs_gestao_efetivos import material_atribuido_exportar_xls
    return material_atribuido_exportar_xls(request, _config_material_btm())


@login_required(login_url="/login/")
@user_passes_test(admin_btm_adj_cmdt, login_url="/acesso_negado/")
def btm_secretaria_material_atribuido_cartao_arma(request):
    from modulos.gestao.v_views.views_btm_ccs_gestao_efetivos import _material_atribuido_cartao_arma_common
    return _material_atribuido_cartao_arma_common(request, _config_material_btm())
