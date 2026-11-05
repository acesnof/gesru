from datetime import datetime

from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q, Value
from django.db.models import CharField as DBCharField
from django.db.models.functions import Concat
from django.shortcuts import render
from django.utils import timezone
from django.utils.html import strip_tags

from modulos.administracao.models import FeriadosGlobal
from modulos.gestao.decorators import *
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

MODULO_GESTAO_EFETIVOS = "secpes"


GESTAO_EFETIVOS_CONFIG = {
    "secpes": {
        "titulo_topo": "SECÇÃO DE PESSOAL",
        "base_url_gestao": "/gestao/em/secpes/pessoal",
        "subunidades": ["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"],
        "barra_lateral_ativo_template": "barra_lateral/estado_maior/ativo_em_secpes_gestao_efetivos.html",
        "barra_lateral_template": "gestao/em/secpes/pessoal/gestao_efetivos/barra_lateral.html",
        "url_lista_name": "em_secpes_pessoal_gestao_efetivos_previsao_efetivo_lista",
        "breadcrumbs": [
            {"label": "Início", "url": "/inicio/"},
            {"label": "Estado Maior", "url": "/gestao/em/"},
            {"label": "Secção de Pessoal", "url": "/gestao/em/secpes/"},
            {"label": "Pessoal", "url": "/gestao/em/secpes/pessoal/"},
            {"label": "Gestão de Efetivos", "url": "/gestao/em/secpes/pessoal/gestao_efetivos/"},
            {"label": "Gestão de Efetivos", "url": None},
        ],
    },
}


def _get_config_modulo():
    return GESTAO_EFETIVOS_CONFIG.get(
        MODULO_GESTAO_EFETIVOS,
        GESTAO_EFETIVOS_CONFIG["secpes"]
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
                        "titulo": "Previsão Efetivo",
                        "url": f"{base_url}/gestao_efetivos/previsao_efetivo/",
                        "icone": "fas fa-calendar-check",
                        "tile": "tile-1",
                    },
                    {
                        "titulo": "Alterações Individuais",
                        "url": f"{base_url}/gestao_efetivos/alteracoes_individuais/",
                        "icone": "fas fa-user-edit",
                        "tile": "tile-2",
                    },
                    {
                        "titulo": "Impedimentos",
                        "url": f"{base_url}/gestao_efetivos/impedimentos/",
                        "icone": "fas fa-hammer",
                        "tile": "tile-3",
                    },
                    {
                        "titulo": "Gestão Contratual",
                        "url": f"{base_url}/gestao_efetivos/gestao_contratual/",
                        "icone": "fas fa-file-contract",
                        "tile": "tile-4",
                    },
                    {
                        "titulo": "Requerimentos",
                        "url": f"{base_url}/gestao_efetivos/requerimentos/",
                        "icone": "fas fa-file-signature",
                        "tile": "tile-5",
                    },
                    {
                        "titulo": "Nomeação Pessoal",
                        "url": f"{base_url}/gestao_efetivos/nomeacao_pessoal/",
                        "icone": "fas fa-user-check",
                        "tile": "tile-6",
                    },
                    {
                        "titulo": "Trabalhador / Estudante",
                        "url": f"{base_url}/gestao_efetivos/estatuto/",
                        "icone": "fas fa-laptop-house",
                        "tile": "tile-1",
                    },
                    {
                        "titulo": "Formação Académica",
                        "url": f"{base_url}/gestao_efetivos/formacao_academica/",
                        "icone": "fas fa-book-reader",
                        "tile": "tile-2",
                    },
                    {
                        "titulo": "Cursos / Formações",
                        "url": f"{base_url}/gestao_efetivos/cursos_formacoes/",
                        "icone": "fas fa-graduation-cap",
                        "tile": "tile-3",
                    },
                ],
            },
        ],
    }


# =============================================================================
# PÁGINA PRINCIPAL - GESTÃO DE EFETIVOS
# =============================================================================

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_gestao_efetivos(request):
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
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_gestao_efetivos_previsao_efetivo(request):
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
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_gestao_efetivos_previsao_efetivo_lista(request):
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
