from datetime import datetime
import base64
from html import escape as html_escape
from urllib.parse import urlencode

from django import forms
import barcode
from barcode.writer import SVGWriter
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.db.models import Q, Value, Prefetch, F, Case, When
from django.db.models import IntegerField as DBIntegerField
from django.db.models import CharField as DBCharField
from django.db.models.functions import Concat
from django.db import transaction
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.utils import timezone
from django.utils.html import strip_tags

from modulos.administracao.models import FeriadosGlobal
from modulos.gestao.decorators import *
from modulos.gestao.filters import *
from modulos.gestao.forms import *
from modulos.pessoas.vinculadas.models import (
    PessoaVinculada,
    PessoaVinculadaCarreiraCursos,
    PessoaVinculadaImpedimentoFuncaoCargo,
    PessoaVinculadaMaterialAtribuido,
    PessoaVinculadaSituacaoDiariaIndividual,
    Cursos,
    Generos,
    PessoaVinculadaPedidosAutorizacao,
)


# =============================================================================
# CONFIGURAÇÃO DO MÓDULO
# =============================================================================
# ALTERA SÓ ESTA CHAVE PARA REAPROVEITAR O FICHEIRO:
#
# "ccs"        -> /gestao/ccs/secretaria/
# "compge"     -> /gestao/compge/secretaria/
# "btm"        -> /gestao/btm/secretaria/
# "btm_ccs"    -> /gestao/btm/ccs/secretaria/
# "btm_ctm"    -> /gestao/btm/ctm/secretaria/
# "btm_ctmap"  -> /gestao/btm/ctmap/secretaria/

MODULO_GESTAO_EFETIVOS = ("ccs")


GESTAO_EFETIVOS_CONFIG = {
    "ccs": {
        "titulo_topo": "COMPANHIA DE COMANDO E SERVIÇOS",
        "base_url_gestao": "/gestao/ccs/secretaria",
        "subunidades": ["CCS"],
        "barra_lateral_ativo_template": "barra_lateral/ccs/ativo_gestao_efetivos.html",
        "barra_lateral_template": "gestao/ccs/secretaria/gestao_efetivos/barra_lateral.html",
        "url_lista_name": "ccs_secretaria_gestao_efetivos_previsao_efetivo_lista",
        "url_material_atribuido_name": "ccs_secretaria_material_atribuido",
        "url_material_adicionar_name": "ccs_secretaria_material_atribuido_adicionar",
        "url_material_editar_name": "ccs_secretaria_material_atribuido_editar",
        "url_material_apagar_name": "ccs_secretaria_material_atribuido_apagar",
        "url_material_cartoes_name": "ccs_secretaria_material_atribuido_cartao_arma",
        "url_material_exportar_name": "ccs_secretaria_material_atribuido_exportar_xls",
        "template_material_index": "gestao/comum/gestao_efetivos/material/atribuicao.html",
        "template_material_adicionar": "gestao/ccs/secretaria/gestao_efetivos/material_atribuido/adicionar.html",
        "template_material_editar": "gestao/ccs/secretaria/gestao_efetivos/material_atribuido/editar.html",
        "cartoes": {
            "titulo_topo": "CCS",
            "subunidade_extenso": "Companhia de Comando e Serviços",
            "logo": "img/logos/ccs_logo.png",
        },
        "breadcrumbs": [
            {"label": "Início", "url": "/inicio/"},
            {"label": "CCS", "url": "/gestao/ccs/"},
            {"label": "Secretaria", "url": "/gestao/ccs/secretaria/"},
            {"label": "Gestão de Efetivos", "url": "/gestao/ccs/secretaria/gestao_efetivos/"},
            {"label": "Gestão de Efetivos", "url": None},
        ],
    },

    "compge": {
        "titulo_topo": "COMPANHIA DE GUERRA ELETRÓNICA",
        "base_url_gestao": "/gestao/compge/secretaria",
        "subunidades": ["CompGE"],
        "barra_lateral_ativo_template": "barra_lateral/compge/ativo_gestao_efetivos.html",
        "barra_lateral_template": "gestao/compge/secretaria/gestao_efetivos/barra_lateral.html",
        "url_lista_name": "compge_secretaria_gestao_efetivos_previsao_efetivo_lista",
        "url_material_atribuido_name": "compge_secretaria_material_atribuido",
        "url_material_adicionar_name": "compge_secretaria_material_atribuido_adicionar",
        "url_material_editar_name": "compge_secretaria_material_atribuido_editar",
        "url_material_apagar_name": "compge_secretaria_material_atribuido_apagar",
        "url_material_cartoes_name": "compge_secretaria_material_atribuido_cartao_arma",
        "url_material_exportar_name": "compge_secretaria_material_atribuido_exportar_xls",
        "template_material_index": "gestao/comum/gestao_efetivos/material/atribuicao.html",
        "template_material_adicionar": "gestao/compge/secretaria/gestao_efetivos/material_atribuido/adicionar.html",
        "template_material_editar": "gestao/compge/secretaria/gestao_efetivos/material_atribuido/editar.html",
        "cartoes": {
            "titulo_topo": "CompGE",
            "subunidade_extenso": "Companhia de Guerra Eletrónica",
            "logo": "img/logos/compge_logo.png",
        },
        "breadcrumbs": [
            {"label": "Início", "url": "/inicio/"},
            {"label": "CompGE", "url": "/gestao/compge/"},
            {"label": "Secretaria", "url": "/gestao/compge/secretaria/"},
            {"label": "Gestão de Efetivos", "url": "/gestao/compge/secretaria/gestao_efetivos/"},
            {"label": "Gestão de Efetivos", "url": None},
        ],
    },

    "btm": {
        "titulo_topo": "BATALHÃO DE TRANSMISSÕES",
        "base_url_gestao": "/gestao/btm/secretaria",
        "subunidades": ["BTm/CCS", "BTm/CTm", "BTm/CTmAp"],
        "barra_lateral_ativo_template": "barra_lateral/btm/ativo_secretaria_gestao_efetivos.html",
        "barra_lateral_template": "gestao/btm/secretaria/gestao_efetivos/barra_lateral.html",
        "url_lista_name": "btm_secretaria_gestao_efetivos_previsao_efetivo_lista",
        "url_material_atribuido_name": "btm_secretaria_material_atribuido",
        "url_material_adicionar_name": "btm_secretaria_material_atribuido_adicionar",
        "url_material_editar_name": "btm_secretaria_material_atribuido_editar",
        "url_material_apagar_name": "btm_secretaria_material_atribuido_apagar",
        "url_material_cartoes_name": "btm_secretaria_material_atribuido_cartao_arma",
        "url_material_exportar_name": "btm_secretaria_material_atribuido_exportar_xls",
        "template_material_index": "gestao/comum/gestao_efetivos/material/atribuicao.html",
        "template_material_adicionar": "gestao/btm/secretaria/gestao_efetivos/material_atribuido/adicionar.html",
        "template_material_editar": "gestao/btm/secretaria/gestao_efetivos/material_atribuido/editar.html",
        "cartoes": {
            "titulo_topo": "BTm",
            "subunidade_extenso": "Batalhão de Transmissões",
            "logo": "img/logos/btm_logo.png",
        },
        "breadcrumbs": [
            {"label": "Início", "url": "/inicio/"},
            {"label": "BTm", "url": "/gestao/btm/"},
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
        "barra_lateral_template": "gestao/btm/ccs/secretaria/gestao_efetivos/barra_lateral.html",
        "url_lista_name": "btm_ccs_secretaria_gestao_efetivos_previsao_efetivo_lista",
        "url_material_atribuido_name": "btm_ccs_secretaria_material_atribuido",
        "url_material_adicionar_name": "btm_ccs_secretaria_material_atribuido_adicionar",
        "url_material_editar_name": "btm_ccs_secretaria_material_atribuido_editar",
        "url_material_apagar_name": "btm_ccs_secretaria_material_atribuido_apagar",
        "url_material_cartoes_name": "btm_ccs_secretaria_material_atribuido_cartao_arma",
        "url_material_exportar_name": "btm_ccs_secretaria_material_atribuido_exportar_xls",
        "template_material_index": "gestao/comum/gestao_efetivos/material/atribuicao.html",
        "template_material_adicionar": "gestao/btm/ccs/secretaria/gestao_efetivos/material_atribuido/adicionar.html",
        "template_material_editar": "gestao/btm/ccs/secretaria/gestao_efetivos/material_atribuido/editar.html",
        "cartoes": {
            "titulo_topo": "CCS/BTm",
            "subunidade_extenso": "Companhia de Comando e Serviços do Batalhão de Transmissões",
            "logo": "img/logos/btm_logo.png",
        },
        "breadcrumbs": [
            {"label": "Início", "url": "/inicio/"},
            {"label": "BTm", "url": "/gestao/btm/"},
            {"label": "CCS", "url": "/gestao/btm/ccs/"},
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
        "barra_lateral_template": "gestao/btm/ctm/secretaria/gestao_efetivos/barra_lateral.html",
        "url_lista_name": "btm_ctm_secretaria_gestao_efetivos_previsao_efetivo_lista",
        "url_material_atribuido_name": "btm_ctm_secretaria_material_atribuido",
        "url_material_adicionar_name": "btm_ctm_secretaria_material_atribuido_adicionar",
        "url_material_editar_name": "btm_ctm_secretaria_material_atribuido_editar",
        "url_material_apagar_name": "btm_ctm_secretaria_material_atribuido_apagar",
        "url_material_cartoes_name": "btm_ctm_secretaria_material_atribuido_cartao_arma",
        "url_material_exportar_name": "btm_ctm_secretaria_material_atribuido_exportar_xls",
        "template_material_index": "gestao/comum/gestao_efetivos/material/atribuicao.html",
        "template_material_adicionar": "gestao/btm/ctm/secretaria/gestao_efetivos/material_atribuido/adicionar.html",
        "template_material_editar": "gestao/btm/ctm/secretaria/gestao_efetivos/material_atribuido/editar.html",
        "cartoes": {
            "titulo_topo": "CTm",
            "subunidade_extenso": "Companhia de Transmissões",
            "logo": "img/logos/btm_logo.png",
        },
        "breadcrumbs": [
            {"label": "Início", "url": "/inicio/"},
            {"label": "BTm", "url": "/gestao/btm/"},
            {"label": "CTm", "url": "/gestao/btm/ctm/"},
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
        "barra_lateral_template": "gestao/btm/ctmap/secretaria/gestao_efetivos/barra_lateral.html",
        "url_lista_name": "btm_ctmap_secretaria_gestao_efetivos_previsao_efetivo_lista",
        "url_material_atribuido_name": "btm_ctmap_secretaria_material_atribuido",
        "url_material_adicionar_name": "btm_ctmap_secretaria_material_atribuido_adicionar",
        "url_material_editar_name": "btm_ctmap_secretaria_material_atribuido_editar",
        "url_material_apagar_name": "btm_ctmap_secretaria_material_atribuido_apagar",
        "url_material_cartoes_name": "btm_ctmap_secretaria_material_atribuido_cartao_arma",
        "url_material_exportar_name": "btm_ctmap_secretaria_material_atribuido_exportar_xls",
        "template_material_index": "gestao/comum/gestao_efetivos/material/atribuicao.html",
        "template_material_adicionar": "gestao/btm/ctmap/secretaria/gestao_efetivos/material_atribuido/adicionar.html",
        "template_material_editar": "gestao/btm/ctmap/secretaria/gestao_efetivos/material_atribuido/editar.html",
        "cartoes": {
            "titulo_topo": "CTmAp",
            "subunidade_extenso": "Companhia de Transmissões de Apoio",
            "logo": "img/logos/btm_logo.png",
        },
        "breadcrumbs": [
            {"label": "Início", "url": "/inicio/"},
            {"label": "BTm", "url": "/gestao/btm/"},
            {"label": "CTmAp", "url": "/gestao/btm/ctmap/"},
            {"label": "Secretaria", "url": "/gestao/btm/ctmap/secretaria/"},
            {"label": "Gestão de Efetivos", "url": "/gestao/btm/ctmap/secretaria/gestao_efetivos/"},
            {"label": "Gestão de Efetivos", "url": None},
        ],
    },
}


def _get_config_modulo():
    return GESTAO_EFETIVOS_CONFIG.get(
        MODULO_GESTAO_EFETIVOS,
        GESTAO_EFETIVOS_CONFIG["ccs"]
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
        posto_abrev = getattr(posto_obj, "abreviatura", "") or ""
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


def _get_url_limpar_cartoes():
    return f"{_get_base_url()}/gestao_efetivos/material_atribuido/cartoes/imprimir/"


def _get_config_dashboard_modulo():
    """
    Configuração da página principal da Gestão de Efetivos.

    Esta função usa sempre MODULO_GESTAO_EFETIVOS.
    Assim, ao mudares a chave no topo do ficheiro, os botões, sidebar,
    breadcrumbs e links ficam logo ajustados.
    """

    config = _get_config_modulo()
    base_url = _get_base_url()

    return {
        "titulo_topo": config["titulo_topo"],
        "barra_lateral_ativo_template": config["barra_lateral_ativo_template"],
        "barra_lateral_template": config["barra_lateral_template"],
        "breadcrumbs": config["breadcrumbs"],

        "seccoes_dashboard": [
            {
                "titulo": "Pessoal",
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
            {
                "titulo": "Material",
                "icone": "fas fa-boxes",
                "botoes": [
                    {
                        "titulo": "Material Atribuído",
                        "url": f"{base_url}/gestao_efetivos/material_atribuido/",
                        "icone": "fas fa-box-open",
                        "tile": "tile-1",
                    },
                    {
                        "titulo": "Cartões de Arma",
                        "url": f"{base_url}/gestao_efetivos/material_atribuido/cartoes/imprimir/",
                        "icone": "fas fa-address-card",
                        "tile": "tile-2",
                    },
                ],
            },
        ],
    }


# =============================================================================
# PÁGINA PRINCIPAL - GESTÃO DE EFETIVOS
# =============================================================================

@login_required(login_url="/login/")
@user_passes_test(admin_ccs_secretaria, login_url="/acesso_negado/")
def ccs_secretaria_gestao_efetivos(request):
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
@user_passes_test(admin_ccs_secretaria, login_url="/acesso_negado/")
def ccs_secretaria_gestao_efetivos_previsao_efetivo(request):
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
@user_passes_test(admin_ccs_secretaria, login_url="/acesso_negado/")
def ccs_secretaria_gestao_efetivos_previsao_efetivo_lista(request):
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
# MATERIAL ATRIBUÍDO
# =============================================================================

def _is_ajax(request):
    return request.headers.get("x-requested-with") == "XMLHttpRequest"


def _get_pessoas_material_atribuido(config):
    """
    Devolve os militares/civis da subunidade configurada, com o material
    atribuído já carregado para evitar queries repetidas no template.
    """

    pessoas = (
        PessoaVinculada.objects
        .filter(
            Q(user__pessoa_vinculada__conta_administrativa=False),
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões"),
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=config["subunidades"]),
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
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "user__pessoa_vinculada_identificacao__situacao_atual",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
            "user__pessoa_vinculada_carreira_qualificacao",
            "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
            "user__pessoa_vinculada_carreira_qualificacao__area_funcional",
        )
        .prefetch_related(
            Prefetch(
                "user__pessoa_vinculada_material_atribuido",
                queryset=PessoaVinculadaMaterialAtribuido.objects.order_by(
                    "tipo",
                    "descricao",
                    "numero",
                    "id",
                ),
                to_attr="material_atribuido_cache"
            )
        )
        .order_by(
            F("user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem").asc(nulls_last=True),
            "apelido_em_uso",
            "nome",
        )
        .distinct()
    )

    pessoas = list(pessoas)

    for pessoa in pessoas:
        materiais = list(getattr(pessoa.user, "material_atribuido_cache", []))
        pessoa.material_atribuido_lista = materiais
        pessoa.total_material_atribuido = len(materiais)
        pessoa.material_adicionar_url = reverse(
            config["url_material_adicionar_name"],
            kwargs={"pk": pessoa.user_id}
        )

        identificacao = getattr(pessoa.user, "pessoa_vinculada_identificacao", None)
        colocacao = getattr(pessoa.user, "pessoa_vinculada_colocacao", None)
        carreira = getattr(pessoa.user, "pessoa_vinculada_carreira_qualificacao", None)

        posto = ""
        forma = ""
        arma_servico = ""
        subunidade = ""

        if identificacao and identificacao.posto_categoria_civil:
            posto = identificacao.posto_categoria_civil.abreviatura or ""

        if identificacao and identificacao.forma_prestacao_servico:
            forma = identificacao.forma_prestacao_servico.abreviatura or ""

        if carreira and carreira.arma_servico:
            arma_servico = carreira.arma_servico.abreviatura or ""
        elif carreira and carreira.area_funcional:
            arma_servico = carreira.area_funcional.abreviatura or ""

        if colocacao and colocacao.subunidade:
            subunidade = colocacao.subunidade.abreviatura_interna or colocacao.subunidade.abreviatura or ""

        if forma == "QP":
            pessoa.material_identificacao = " ".join([p for p in [posto, arma_servico, pessoa.nome] if p]).strip()
        else:
            pessoa.material_identificacao = " ".join([p for p in [posto, forma, pessoa.nome] if p]).strip()

        pessoa.material_subunidade = subunidade

        for material in materiais:
            material.editar_url = reverse(
                config["url_material_editar_name"],
                kwargs={"pk": pessoa.user_id, "pkk": material.id}
            )
            material.apagar_url = reverse(
                config["url_material_apagar_name"],
                kwargs={"pk": pessoa.user_id, "pkk": material.id}
            )

    return pessoas


def _get_material_stats(pessoas):
    total_pessoas = len(pessoas)
    total_com_material = 0
    total_material = 0
    tipos = {}

    for pessoa in pessoas:
        materiais = getattr(pessoa, "material_atribuido_lista", [])
        if materiais:
            total_com_material += 1

        total_material += len(materiais)

        for material in materiais:
            tipo = (material.tipo or "Sem tipo").strip() or "Sem tipo"
            tipos[tipo] = tipos.get(tipo, 0) + 1

    tipos_ordenados = [
        {"tipo": tipo, "total": total}
        for tipo, total in sorted(tipos.items(), key=lambda item: item[0].lower())
    ]

    return {
        "total_pessoas": total_pessoas,
        "total_com_material": total_com_material,
        "total_sem_material": total_pessoas - total_com_material,
        "total_material": total_material,
        "total_tipos": len(tipos_ordenados),
        "tipos": tipos_ordenados,
    }




def _get_material_tipo_export_url(config, tipo=None):
    """
    Cria o URL de exportação XLS.

    Quando recebe tipo, exporta apenas esse tipo de material.
    Sem tipo, exporta toda a listagem.
    """

    url = reverse(config["url_material_exportar_name"])

    if tipo:
        return f"{url}?{urlencode({'tipo': tipo})}"

    return url


def _get_material_linhas_exportacao(config, tipo=None):
    """
    Devolve linhas planas para exportar para Excel.
    Respeita sempre a subunidade definida em MODULO_GESTAO_EFETIVOS.
    """

    pessoas = _get_pessoas_material_atribuido(config)
    linhas = []

    tipo_filtrado = (tipo or "").strip().lower()

    for pessoa in pessoas:
        identificacao = getattr(pessoa.user, "pessoa_vinculada_identificacao", None)
        colocacao = getattr(pessoa.user, "pessoa_vinculada_colocacao", None)

        posto = ""
        situacao_atual = ""
        subunidade = pessoa.material_subunidade or ""

        if identificacao:
            if identificacao.posto_categoria_civil:
                posto = identificacao.posto_categoria_civil.abreviatura or ""

            if identificacao.situacao_atual:
                situacao_atual = identificacao.situacao_atual.situacao_atual or ""

        if colocacao and colocacao.subunidade and not subunidade:
            subunidade = colocacao.subunidade.abreviatura_interna or colocacao.subunidade.abreviatura or ""

        for material in getattr(pessoa, "material_atribuido_lista", []):
            material_tipo = (material.tipo or "Sem tipo").strip() or "Sem tipo"

            if tipo_filtrado and material_tipo.lower() != tipo_filtrado:
                continue

            linhas.append({
                "nim": pessoa.user.username or "",
                "posto": posto,
                "nome": pessoa.nome or "",
                "subunidade": subunidade,
                "situacao_atual": situacao_atual,
                "tipo": material_tipo,
                "descricao": material.descricao or "",
                "numero": material.numero or "",
                "data": material.data.strftime("%d/%m/%Y") if material.data else "",
                "observacoes": material.observacoes or "",
            })

    return linhas


def _clean_xls_text(valor):
    valor = str(valor or "")
    return html_escape(valor)


def _render_material_xls_response(*, titulo, subtitulo, linhas, filename):
    """
    Exportação compatível com Excel em formato .xls baseado em HTML.

    Não depende de bibliotecas externas. O Excel abre o ficheiro como folha de cálculo.
    """

    rows_html = []

    for linha in linhas:
        rows_html.append(
            """
            <tr>
                <td>{nim}</td>
                <td>{posto}</td>
                <td>{nome}</td>
                <td>{subunidade}</td>
                <td>{situacao_atual}</td>
                <td>{tipo}</td>
                <td>{descricao}</td>
                <td>{numero}</td>
                <td>{data}</td>
                <td>{observacoes}</td>
            </tr>
            """.format(
                nim=_clean_xls_text(linha["nim"]),
                posto=_clean_xls_text(linha["posto"]),
                nome=_clean_xls_text(linha["nome"]),
                subunidade=_clean_xls_text(linha["subunidade"]),
                situacao_atual=_clean_xls_text(linha["situacao_atual"]),
                tipo=_clean_xls_text(linha["tipo"]),
                descricao=_clean_xls_text(linha["descricao"]),
                numero=_clean_xls_text(linha["numero"]),
                data=_clean_xls_text(linha["data"]),
                observacoes=_clean_xls_text(linha["observacoes"]),
            )
        )

    html = """
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            table {{ border-collapse: collapse; width: 100%; }}
            th, td {{ border: 1px solid #999; padding: 6px; font-size: 11px; }}
            th {{ background: #d9ead3; font-weight: bold; }}
            .titulo {{ font-size: 18px; font-weight: bold; margin-bottom: 4px; }}
            .subtitulo {{ font-size: 12px; margin-bottom: 12px; }}
        </style>
    </head>
    <body>
        <div class="titulo">{titulo}</div>
        <div class="subtitulo">{subtitulo}</div>
        <table>
            <thead>
                <tr>
                    <th>NIM</th>
                    <th>Posto</th>
                    <th>Nome</th>
                    <th>Subunidade</th>
                    <th>Situação</th>
                    <th>Tipo</th>
                    <th>Descrição</th>
                    <th>Número/Identificação</th>
                    <th>Data Atribuição</th>
                    <th>Observações</th>
                </tr>
            </thead>
            <tbody>
                {rows}
            </tbody>
        </table>
    </body>
    </html>
    """.format(
        titulo=_clean_xls_text(titulo),
        subtitulo=_clean_xls_text(subtitulo),
        rows="".join(rows_html),
    )

    response = HttpResponse(html, content_type="application/vnd.ms-excel; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response


def _material_form_bootstrap(form):
    """
    Aplica classes Bootstrap ao formulário sem depender de crispy no fragmento AJAX.
    """

    for field_name, field in form.fields.items():
        widget = field.widget
        css_class = widget.attrs.get("class", "")

        if field_name == "user":
            field.widget = forms.HiddenInput()
            continue

        if widget.__class__.__name__ in ["CheckboxInput"]:
            widget.attrs["class"] = (css_class + " material-check").strip()
        elif widget.__class__.__name__ in ["Textarea"]:
            widget.attrs["class"] = (css_class + " form-control material-modal-control").strip()
            widget.attrs.setdefault("rows", 3)
        else:
            widget.attrs["class"] = (css_class + " form-control material-modal-control").strip()

        if field_name == "data":
            valor_inicial = None

            if getattr(form, "instance", None) is not None:
                valor_inicial = getattr(form.instance, "data", None)

            attrs = widget.attrs.copy()
            attrs["class"] = (attrs.get("class", "") + " form-control material-modal-control material-date-input").strip()
            attrs["type"] = "date"
            attrs.setdefault("placeholder", "aaaa-mm-dd")

            field.input_formats = ["%Y-%m-%d", "%d/%m/%Y"]
            field.widget = forms.DateInput(
                attrs=attrs,
                format="%Y-%m-%d"
            )

            if valor_inicial and not form.is_bound:
                form.initial[field_name] = valor_inicial.strftime("%Y-%m-%d")

    return form


def _material_render_form_fields(form):
    """
    Renderiza os campos do formulário para dentro do modal premium.
    """

    hidden_html = []
    visible_html = []

    for field in form:
        if field.is_hidden:
            hidden_html.append(str(field))
            continue

        errors = field.errors
        error_html = ""
        field_class = "material-modal-field"

        if field.name in ["descricao", "observacoes"]:
            field_class += " material-modal-field-full"

        if errors:
            field_class += " has-error"
            error_html = '<div class="material-field-error">{}</div>'.format(
                " ".join([html_escape(str(error)) for error in errors])
            )

        help_html = ""
        if field.help_text:
            help_html = '<small class="material-field-help">{}</small>'.format(
                html_escape(str(field.help_text))
            )

        visible_html.append(
            """
            <div class="{field_class}">
                <label>{label}</label>
                {field}
                {help_html}
                {error_html}
            </div>
            """.format(
                field_class=field_class,
                label=html_escape(str(field.label or "")),
                field=str(field),
                help_html=help_html,
                error_html=error_html,
            )
        )

    non_field_errors = ""
    if form.non_field_errors():
        non_field_errors = '<div class="alert alert-danger material-modal-alert">{}</div>'.format(
            " ".join([html_escape(str(error)) for error in form.non_field_errors()])
        )

    return "{}{}<div class=\"material-modal-grid\">{}</div>".format(
        "".join(hidden_html),
        non_field_errors,
        "".join(visible_html)
    )


def _material_modal_form_html(
        *,
        titulo,
        subtitulo,
        icon,
        form,
        action_url,
        submit_text="Gravar",
        submit_icon="fa fa-save",
        accent_class="material-modal-accent-green"
):
    """
    HTML premium para os modais AJAX de adicionar/editar material.
    """

    form = _material_form_bootstrap(form)
    form_html = _material_render_form_fields(form)

    return """
        <form method="post"
              action="{action_url}"
              class="js-material-ajax-form"
              autocomplete="off">

            <div class="modal-header material-modal-header {accent_class}">
                <button type="button"
                        class="close material-modal-close"
                        data-dismiss="modal">
                    <span aria-hidden="true">×</span>
                    <span class="sr-only">Fechar</span>
                </button>

                <div class="material-modal-title-wrap">
                    <div class="material-modal-title-icon">
                        <i class="{icon}"></i>
                    </div>

                    <div>
                        <h4 class="modal-title">{titulo}</h4>
                        <small>{subtitulo}</small>
                    </div>
                </div>
            </div>

            <div class="modal-body material-modal-body">
                {form_html}
            </div>

            <div class="modal-footer material-modal-footer">
                <button type="button"
                        class="material-btn material-btn-light"
                        data-dismiss="modal">
                    <i class="fa fa-times"></i> Fechar
                </button>

                <button type="submit"
                        class="material-btn material-btn-green">
                    <i class="{submit_icon}"></i> {submit_text}
                </button>
            </div>
        </form>
    """.format(
        action_url=html_escape(action_url),
        accent_class=html_escape(accent_class),
        icon=html_escape(icon),
        titulo=html_escape(titulo),
        subtitulo=html_escape(str(subtitulo)),
        form_html=form_html,
        submit_icon=html_escape(submit_icon),
        submit_text=html_escape(submit_text),
    )


def _material_modal_delete_html(*, material, pessoa, action_url):
    """
    HTML premium para confirmação AJAX de apagar material.
    """

    descricao = material.descricao or "Material sem descrição"
    numero = material.numero or "Sem número/identificação"
    tipo = material.tipo or "Sem tipo"

    return """
        <form method="post"
              action="{action_url}"
              class="js-material-ajax-form">

            <div class="modal-header material-modal-header material-modal-accent-red">
                <button type="button"
                        class="close material-modal-close"
                        data-dismiss="modal">
                    <span aria-hidden="true">×</span>
                    <span class="sr-only">Fechar</span>
                </button>

                <div class="material-modal-title-wrap">
                    <div class="material-modal-title-icon">
                        <i class="fa fa-trash"></i>
                    </div>

                    <div>
                        <h4 class="modal-title">Apagar material</h4>
                        <small>Confirmação de remoção do material atribuído</small>
                    </div>
                </div>
            </div>

            <div class="modal-body material-modal-body">
                <div class="material-delete-warning">
                    <div class="material-delete-icon">
                        <i class="fa fa-exclamation-triangle"></i>
                    </div>

                    <div>
                        <strong>Tem a certeza que pretende apagar este material?</strong>
                        <p>Esta ação remove definitivamente o registo da atribuição.</p>
                    </div>
                </div>

                <div class="material-delete-card">
                    <div>
                        <span>Militar/Civil</span>
                        <strong>{pessoa_nome}</strong>
                    </div>

                    <div>
                        <span>Tipo</span>
                        <strong>{tipo}</strong>
                    </div>

                    <div>
                        <span>Descrição</span>
                        <strong>{descricao}</strong>
                    </div>

                    <div>
                        <span>Número/Identificação</span>
                        <strong>{numero}</strong>
                    </div>
                </div>
            </div>

            <div class="modal-footer material-modal-footer">
                <button type="button"
                        class="material-btn material-btn-light"
                        data-dismiss="modal">
                    <i class="fa fa-times"></i> Cancelar
                </button>

                <button type="submit"
                        class="material-btn material-btn-red">
                    <i class="fa fa-trash"></i> Apagar
                </button>
            </div>
        </form>
    """.format(
        action_url=html_escape(action_url),
        pessoa_nome=html_escape(getattr(pessoa, "nome", "") or str(pessoa)),
        tipo=html_escape(tipo),
        descricao=html_escape(descricao),
        numero=html_escape(numero),
    )



def _get_material_lista_plana(pessoas):
    """
    Cria uma lista plana de material, sem expansão por pessoa.
    Usada pela vista alternativa da página Material Atribuído.
    """

    materiais_lista = []

    for pessoa in pessoas:
        identificacao = getattr(pessoa.user, "pessoa_vinculada_identificacao", None)
        posto = ""
        situacao_atual = ""

        if identificacao:
            if identificacao.posto_categoria_civil:
                posto = identificacao.posto_categoria_civil.abreviatura or ""

            if identificacao.situacao_atual:
                situacao_atual = identificacao.situacao_atual.situacao_atual or ""

        for material in getattr(pessoa, "material_atribuido_lista", []):
            tipo = (material.tipo or "Sem tipo").strip() or "Sem tipo"
            descricao = material.descricao or ""
            numero = material.numero or ""

            material.lista_tipo = tipo
            material.lista_descricao = descricao
            material.lista_numero = numero
            material.lista_data = material.data
            material.lista_observacoes = material.observacoes or ""
            material.lista_pessoa_nim = pessoa.user.username or ""
            material.lista_pessoa_posto = posto
            material.lista_pessoa_nome = pessoa.material_identificacao or pessoa.nome or ""
            material.lista_pessoa_subunidade = pessoa.material_subunidade or ""
            material.lista_pessoa_situacao = situacao_atual
            material.lista_entregue_a = " ".join([
                item for item in [material.lista_pessoa_nim, material.lista_pessoa_nome]
                if item
            ]).strip()
            material.lista_search = " ".join([
                material.lista_tipo,
                material.lista_descricao,
                material.lista_numero,
                material.lista_observacoes,
                material.lista_entregue_a,
                material.lista_pessoa_subunidade,
                material.lista_pessoa_situacao,
            ]).strip()

            materiais_lista.append(material)

    materiais_lista.sort(
        key=lambda material: (
            (material.lista_tipo or "").lower(),
            (material.lista_descricao or "").lower(),
            (material.lista_numero or "").lower(),
            (material.lista_entregue_a or "").lower(),
        )
    )

    return materiais_lista


@login_required(login_url="/login/")
@user_passes_test(admin_ccs_secretaria, login_url="/acesso_negado/")
def ccs_secretaria_material_atribuido(request):
    config = _get_config_modulo()

    pessoas = _get_pessoas_material_atribuido(config)
    stats = _get_material_stats(pessoas)

    pesquisa = (request.GET.get("q") or "").strip()

    if pesquisa:
        pesquisa_lower = pesquisa.lower()
        pessoas = [
            pessoa for pessoa in pessoas
            if pesquisa_lower in (pessoa.nome or "").lower()
            or pesquisa_lower in (pessoa.apelido_em_uso or "").lower()
            or pesquisa_lower in (pessoa.user.username or "").lower()
            or any(
                pesquisa_lower in (material.descricao or "").lower()
                or pesquisa_lower in (material.numero or "").lower()
                or pesquisa_lower in (material.tipo or "").lower()
                for material in getattr(pessoa, "material_atribuido_lista", [])
            )
        ]

    tipos_material = []

    for item in stats["tipos"]:
        tipos_material.append({
            "tipo": item["tipo"],
            "total": item["total"],
            "export_url": _get_material_tipo_export_url(config, item["tipo"]),
        })

    materiais_lista = _get_material_lista_plana(pessoas)

    context = {
        "pessoas_material": pessoas,
        "materiais_lista": materiais_lista,
        "material_stats": stats,
        "tipos_material": tipos_material,
        "pesquisa": pesquisa,

        "titulo_topo": config["titulo_topo"],
        "breadcrumbs": config["breadcrumbs"],
        "barra_lateral_ativo_template": config["barra_lateral_ativo_template"],
        "barra_lateral_template": config["barra_lateral_template"],
        "base_url_gestao": config["base_url_gestao"],
        "url_cartoes_arma": reverse(config["url_material_cartoes_name"]),
        "url_exportar_tudo": _get_material_tipo_export_url(config),
    }

    return render(
        request,
        config["template_material_index"],
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_ccs_secretaria, login_url="/acesso_negado/")
def ccs_secretaria_material_atribuido_adicionar(request, pk=None):
    config = _get_config_modulo()
    user = get_object_or_404(User, id=pk)

    form = PessoaVinculadaMaterialAtribuidoForm(
        request.POST or None,
        request.FILES or None,
        initial={"user": user.id}
    )

    if "user" in form.fields:
        form.fields["user"].initial = user.id

    if request.method == "POST":
        if form.is_valid():
            instance = form.save(commit=False)
            instance.user = user
            instance.save()

            messages.success(request, "Material atribuído com sucesso!")

            if _is_ajax(request):
                return JsonResponse({
                    "success": True,
                    "message": "Material atribuído com sucesso!",
                    "redirect_url": reverse(config["url_material_atribuido_name"]),
                })

            return HttpResponseRedirect(reverse(config["url_material_atribuido_name"]))

        if _is_ajax(request):
            modal_html = _material_modal_form_html(
                titulo="Adicionar material",
                subtitulo=getattr(user, "pessoa_vinculada", user),
                icon="fa fa-plus",
                form=form,
                action_url=reverse(config["url_material_adicionar_name"], kwargs={"pk": user.id}),
                submit_text="Adicionar",
                submit_icon="fa fa-check",
                accent_class="material-modal-accent-green",
            )

            return JsonResponse({
                "success": False,
                "modal_html": modal_html,
                "message": "Corrija os campos assinalados.",
            }, status=400)

    modal_html = _material_modal_form_html(
        titulo="Adicionar material",
        subtitulo=getattr(user, "pessoa_vinculada", user),
        icon="fa fa-plus",
        form=form,
        action_url=reverse(config["url_material_adicionar_name"], kwargs={"pk": user.id}),
        submit_text="Adicionar",
        submit_icon="fa fa-check",
        accent_class="material-modal-accent-green",
    )

    return JsonResponse({"success": True, "modal_html": modal_html})


@login_required(login_url="/login/")
@user_passes_test(admin_ccs_secretaria, login_url="/acesso_negado/")
def ccs_secretaria_material_atribuido_editar(request, pk=None, pkk=None):
    config = _get_config_modulo()

    user = get_object_or_404(User, id=pk)
    material = get_object_or_404(
        PessoaVinculadaMaterialAtribuido,
        user_id=pk,
        id=pkk
    )

    form = PessoaVinculadaMaterialAtribuidoForm(
        request.POST or None,
        request.FILES or None,
        instance=material
    )

    if request.method == "POST":
        if form.is_valid():
            instance = form.save(commit=False)
            instance.user = user
            instance.save()

            messages.success(request, "Material atribuído editado com sucesso!")

            if _is_ajax(request):
                return JsonResponse({
                    "success": True,
                    "message": "Material atribuído editado com sucesso!",
                    "redirect_url": reverse(config["url_material_atribuido_name"]),
                })

            return HttpResponseRedirect(reverse(config["url_material_atribuido_name"]))

        if _is_ajax(request):
            modal_html = _material_modal_form_html(
                titulo="Editar material",
                subtitulo=getattr(user, "pessoa_vinculada", user),
                icon="fa fa-pencil",
                form=form,
                action_url=reverse(config["url_material_editar_name"], kwargs={"pk": user.id, "pkk": material.id}),
                submit_text="Guardar alterações",
                submit_icon="fa fa-save",
                accent_class="material-modal-accent-blue",
            )

            return JsonResponse({
                "success": False,
                "modal_html": modal_html,
                "message": "Corrija os campos assinalados.",
            }, status=400)

    modal_html = _material_modal_form_html(
        titulo="Editar material",
        subtitulo=getattr(user, "pessoa_vinculada", user),
        icon="fa fa-pencil",
        form=form,
        action_url=reverse(config["url_material_editar_name"], kwargs={"pk": user.id, "pkk": material.id}),
        submit_text="Guardar alterações",
        submit_icon="fa fa-save",
        accent_class="material-modal-accent-blue",
    )

    return JsonResponse({"success": True, "modal_html": modal_html})


@login_required(login_url="/login/")
@user_passes_test(admin_ccs_secretaria, login_url="/acesso_negado/")
def ccs_secretaria_material_atribuido_apagar(request, pk=None, pkk=None):
    config = _get_config_modulo()

    user = get_object_or_404(User, id=pk)
    pessoa = getattr(user, "pessoa_vinculada", user)

    material = get_object_or_404(
        PessoaVinculadaMaterialAtribuido,
        user_id=pk,
        id=pkk
    )

    if request.method == "POST":
        material.delete()

        messages.success(request, "Material atribuído apagado com sucesso!")

        if _is_ajax(request):
            return JsonResponse({
                "success": True,
                "message": "Material atribuído apagado com sucesso!",
                "redirect_url": reverse(config["url_material_atribuido_name"]),
            })

        return HttpResponseRedirect(reverse(config["url_material_atribuido_name"]))

    modal_html = _material_modal_delete_html(
        material=material,
        pessoa=pessoa,
        action_url=reverse(config["url_material_apagar_name"], kwargs={"pk": user.id, "pkk": material.id})
    )

    return JsonResponse({"success": True, "modal_html": modal_html})




@login_required(login_url="/login/")
@user_passes_test(admin_ccs_secretaria, login_url="/acesso_negado/")
def ccs_secretaria_material_atribuido_exportar_xls(request):
    config = _get_config_modulo()

    tipo = (request.GET.get("tipo") or "").strip()
    linhas = _get_material_linhas_exportacao(config, tipo=tipo)

    if tipo:
        titulo = f"Material Atribuído - {tipo}"
        subtitulo = f"{config['titulo_topo']} · Lista filtrada por tipo de material"
        filename_tipo = tipo.lower().replace(" ", "_").replace("/", "_").replace("\\", "_")
        filename = f"material_atribuido_{filename_tipo}.xls"
    else:
        titulo = "Material Atribuído"
        subtitulo = f"{config['titulo_topo']} · Lista completa"
        filename = "material_atribuido_todos.xls"

    return _render_material_xls_response(
        titulo=titulo,
        subtitulo=subtitulo,
        linhas=linhas,
        filename=filename,
    )


# =============================================================================
# CARTÕES DE ARMA - MATERIAL ATRIBUÍDO
# =============================================================================

def _gerar_codigo_barras_nim_data_uri(nim):
    """
    Gera o código de barras Code128 em memória.

    Não grava imagem em /mediafiles/.
    Não depende do campo reserva_10.barcode.
    O mesmo NIM gera sempre o mesmo código.
    """

    nim = str(nim or "").strip()

    if not nim:
        return ""

    buffer = BytesIO()

    codigo = barcode.get(
        "code128",
        nim,
        writer=SVGWriter()
    )

    codigo.write(
        buffer,
        options={
            "module_width": 0.22,
            "module_height": 8,
            "quiet_zone": 1.5,
            "font_size": 0,
            "text_distance": 1,
            "write_text": False,
        }
    )

    svg_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")

    return f"data:image/svg+xml;base64,{svg_base64}"


def _get_posto_cartao_arma(pessoa_vinculada):
    """
    Monta o texto do posto/forma/arma para aparecer no cartão.
    """

    user = pessoa_vinculada.user

    identificacao = getattr(user, "pessoa_vinculada_identificacao", None)
    carreira = getattr(user, "pessoa_vinculada_carreira_qualificacao", None)

    posto = ""
    forma = ""
    arma = ""

    if identificacao and identificacao.posto_categoria_civil:
        posto = identificacao.posto_categoria_civil.abreviatura or ""

    if identificacao and identificacao.forma_prestacao_servico:
        forma = identificacao.forma_prestacao_servico.abreviatura or ""

    if carreira and carreira.arma_servico:
        arma = carreira.arma_servico.abreviatura or ""

    if forma in ["RV", "RC", "RCE"]:
        return f"{posto} {forma}".strip()

    if forma == "QP":
        return f"{posto} {arma}".strip()

    return posto.strip()


def _material_atribuido_cartao_arma_common(request):
    """
    View comum para imprimir cartões de arma.

    Usa sempre MODULO_GESTAO_EFETIVOS.
    """

    config = _get_config_modulo()
    cartoes_config = config["cartoes"]

    pessoa_id = request.GET.get("pessoa_id")

    pessoas_vinculadas_base = (
        PessoaVinculada.objects
        .filter(
            Q(user__pessoa_vinculada__conta_administrativa=False),
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões"),
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=config["subunidades"]),
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=[
                "Ativo",
                "Adido",
                "Adido Permanente",
                "Soldado Recruta",
            ])
        )
        .select_related(
            "user",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "user__pessoa_vinculada_identificacao__situacao_atual",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
            "user__pessoa_vinculada_carreira_qualificacao",
            "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
        )
        .prefetch_related(
            Prefetch(
                "user__pessoa_vinculada_material_atribuido",
                queryset=PessoaVinculadaMaterialAtribuido.objects.filter(
                    tipo="MATERIAL DE GUERRA - ARMA"
                ).order_by("numero", "id"),
                to_attr="armas_cartao"
            )
        )
        .order_by(
            F("user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem").asc(nulls_last=True),
            "apelido_em_uso",
            "nome",
        )
        .distinct()
    )

    pessoas_dropdown = list(pessoas_vinculadas_base)

    pessoas_para_imprimir = pessoas_vinculadas_base

    if pessoa_id:
        try:
            pessoa_id_int = int(pessoa_id)
            pessoas_para_imprimir = pessoas_para_imprimir.filter(user_id=pessoa_id_int)
        except (TypeError, ValueError):
            pessoas_para_imprimir = pessoas_para_imprimir.none()

    pessoas_para_imprimir = list(pessoas_para_imprimir)

    for pessoa in pessoas_para_imprimir:
        pessoa.codigo_barras_nim = _gerar_codigo_barras_nim_data_uri(
            pessoa.user.username
        )

        pessoa.posto_cartao_arma = _get_posto_cartao_arma(pessoa)

        armas = getattr(pessoa.user, "armas_cartao", [])

        pessoa.armas_cartao_texto = ", ".join(
            [
                str(material.numero).strip()
                for material in armas
                if getattr(material, "numero", None)
            ]
        )

    context = {
        "pessoas_dropdown": pessoas_dropdown,
        "pessoas_para_imprimir": pessoas_para_imprimir,
        "pessoa_selecionada_id": str(pessoa_id or ""),
        "total_cartoes": len(pessoas_para_imprimir),

        "titulo_topo": cartoes_config["titulo_topo"],
        "subunidade_extenso": cartoes_config["subunidade_extenso"],
        "logo_subunidade": cartoes_config["logo"],
        "url_limpar": _get_url_limpar_cartoes(),

        "breadcrumbs": config["breadcrumbs"],
        "barra_lateral_ativo_template": config["barra_lateral_ativo_template"],
        "barra_lateral_template": config["barra_lateral_template"],
        "base_url_gestao": config["base_url_gestao"],
    }

    return render(
        request,
        "gestao/comum/gestao_efetivos/material/cartoes.html",
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_ccs_adj_cmdt, login_url="/acesso_negado/")
def ccs_secretaria_material_atribuido_cartao_arma(request):
    return _material_atribuido_cartao_arma_common(request)


@login_required(login_url="/login/")
@user_passes_test(admin_ccs_secretaria, login_url='/acesso_negado/')
def ccs_secretaria_gestao_autorizacoes(request, acao=None, pk=None):
    return _gestao_autorizacoes_common(request, _get_config_modulo(), acao=acao, pk=pk)


def _gestao_autorizacoes_common(request, config, acao=None, pk=None):
    pessoas = PessoaVinculada.objects.filter(
        conta_administrativa=False,
        user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=config['subunidades'],
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso='Regimento de Transmissões',
    ).select_related(
        'user', 'user__pessoa_vinculada_identificacao',
        'user__pessoa_vinculada_identificacao__posto_categoria_civil',
        'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
        'user__pessoa_vinculada_carreira_qualificacao__arma_servico',
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
    pedidos = PessoaVinculadaPedidosAutorizacao.objects.filter(
        quem_pede_autorizacao_id__in=pessoas.values('user_id')
    )
    base_url = config['base_url_gestao'] + '/gestao_efetivos/gestao_autorizacoes/'
    pessoas_selecionaveis = pessoas.filter(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=[
            'Ativo', 'Adido', 'Adido Permanente',
        ],
        user__pessoa_vinculada_colocacao__subunidade__isnull=False,
    ).annotate(
        ordem_situacao=Case(
            When(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual='Ativo', then=Value(0)),
            default=Value(1), output_field=DBIntegerField(),
        ),
        ordem_antiguidade=Case(
            When(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual='Ativo',
                 then=F('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')),
        ),
        ordem_posto_adido=Case(
            When(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=['Adido', 'Adido Permanente'],
                 then=F('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')),
        ),
    ).order_by(
        'ordem_situacao', F('ordem_antiguidade').asc(nulls_last=True),
        F('ordem_posto_adido').asc(nulls_last=True), 'pk',
    )
    if acao:
        if request.method not in ('GET', 'POST') or (acao == 'apagar' and request.method != 'POST'):
            return JsonResponse({'success': False, 'error': 'Método inválido.'}, status=405)
        with transaction.atomic():
            pedido = get_object_or_404(pedidos.select_for_update(), pk=pk) if pk else None
            if pedido and not pedido.pode_ser_alterado:
                return JsonResponse({'success': False, 'error': 'Este pedido já foi decidido. A entidade responsável tem de retirar a decisão primeiro.'}, status=403)
            if acao == 'apagar':
                pedido.delete()
                return JsonResponse({'success': True})
            form = SubunidadePedidoAutorizacaoForm(
                request.POST if request.method == 'POST' else None,
                instance=pedido, pessoas=pessoas_selecionaveis, utilizador=request.user,
            )
            if request.method == 'POST' and form.is_valid():
                objeto = form.save(commit=False)
                if pedido is None:
                    objeto.criado_por = request.user
                objeto.save()
                return JsonResponse({'success': True})
            html = render(request, 'gestao/ai/gestao/pedidos_autorizacao/_form.html', {
                'form': form, 'pedido': pedido, 'gestao_subunidade': True,
                'form_action': base_url + (f'{pk}/editar/' if pk else 'adicionar/'),
            }).content.decode('utf-8')
            return JsonResponse({'success': request.method == 'GET', 'html': html})
    mostrar_todos = request.GET.get('todos') == '1'
    anos = sorted({data.year for campo in ('data_hora_inicio', 'data_hora_fim')
                   for data in pedidos.dates(campo, 'year')}, reverse=True)
    ano = request.GET.get('ano', '')
    if mostrar_todos and ano.isdigit() and int(ano) in anos:
        inicio = timezone.make_aware(datetime(int(ano), 1, 1))
        fim = timezone.make_aware(datetime(int(ano) + 1, 1, 1))
        pedidos = pedidos.filter(data_hora_inicio__lt=fim, data_hora_fim__gte=inicio)
    else:
        ano = ''
    if not mostrar_todos:
        pedidos = pedidos.filter(data_hora_fim__gte=timezone.now())
    tipo = request.GET.get('tipo', '')
    if tipo.isdigit():
        pedidos = pedidos.filter(tipo_id=int(tipo))
    pedidos = pedidos.select_related(
        'tipo', 'quem_pede_autorizacao__pessoa_vinculada',
        'quem_autoriza__pessoa_vinculada', 'decidido_por__pessoa_vinculada',
        'criado_por__pessoa_vinculada',
    )
    context = {
        'pedidos': pedidos, 'mostrar_todos': mostrar_todos, 'anos': anos,
        'ano': ano, 'tipo_selecionado': tipo,
        'tipos': TiposPedidosAutorizacao.objects.all(), 'base_url_autorizacoes': base_url,
        'titulo_topo': config['titulo_topo'], 'base_url_gestao': config['base_url_gestao'],
        'barra_lateral_template': config['barra_lateral_template'],
        'breadcrumbs_autorizacoes': config['breadcrumbs'][:-1] + [
            {'label': 'Gestão de Autorizações', 'url': None},
        ],
    }
    return render(
        request,
        "gestao/comum/gestao_efetivos/gestao_autorizacoes/index.html",
        context
    )
