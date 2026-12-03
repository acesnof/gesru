from django.contrib import messages
from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Count, Exists, F, OuterRef, Q, Subquery
from django.utils import timezone
from datetime import timedelta

from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.permissoes import (
    admin_pesquisas_geral,
    admin_pesquisas_geral_btm,
    admin_pesquisas_geral_btm_ccs,
    admin_pesquisas_geral_btm_ctm,
    admin_pesquisas_geral_btm_ctmap,
    admin_pesquisas_geral_ccs,
    admin_pesquisas_geral_compge,
)
from modulos.qop.models import *
from modulos.administracao.models import PostosCategoriasCivisFiltros, CategoriasMilitares
from modulos.gestao.cartas_conducao import designacao_carta
from modulos.pessoas.vinculadas.models import PessoaVinculadaDescendentes, PessoaVinculadaSituacaoDiariaIndividual


DIAS_EXCLUSAO_PADRAO = 7
DIAS_EXCLUSAO_MAX = 99999


# ==========================================================
# PESQUISAS GERAIS - CONFIGURAÇÃO PREMIUM
# ==========================================================

PESQUISAS_GERAIS_COLUNAS = [
    {
        "codigo": "foto",
        "label": "Foto",
        "grupo": "Identificação",
        "param": "get_foto",
        "default": False,
        "tipo": "foto",
    },
    {
        "codigo": "nim",
        "label": "NIM",
        "grupo": "Identificação",
        "param": "get_nim",
        "default": True,
    },
    {
        "codigo": "posto",
        "label": "Posto",
        "grupo": "Identificação",
        "param": "get_posto",
        "default": True,
    },
    {
        "codigo": "nome",
        "label": "Nome",
        "grupo": "Identificação",
        "param": "get_nome",
        "default": True,
    },
    {
        "codigo": "nr_ordem",
        "label": "N.º Ordem",
        "grupo": "Identificação",
        "param": "get_nr_ordem",
        "default": False,
    },
    {
        "codigo": "subunidade",
        "label": "Subunidade",
        "grupo": "Colocação",
        "param": "get_subunidade",
        "default": True,
    },
    {
        "codigo": "funcao_organica",
        "label": "Função Orgânica",
        "grupo": "Colocação",
        "param": "get_funcao_organica",
        "default": False,
    },
    {
        "codigo": "impedimento",
        "label": "Função/Impedimento",
        "grupo": "Colocação",
        "param": "get_impedimento",
        "default": False,
    },
    {
        "codigo": "regime",
        "label": "Regime",
        "grupo": "Carreira",
        "param": "get_regime",
        "default": False,
    },
    {
        "codigo": "qualificacao",
        "label": "Qualificação",
        "grupo": "Carreira",
        "param": "get_qualificacao",
        "default": False,
    },
    {
        "codigo": "morada",
        "label": "Morada",
        "grupo": "Contactos",
        "param": "get_morada",
        "default": False,
    },
    {
        "codigo": "telemovel_telefone",
        "label": "Telefone/Telemóvel",
        "grupo": "Contactos",
        "param": "get_telemovel_telefone",
        "default": False,
    },
    {
        "codigo": "email",
        "label": "Email",
        "grupo": "Contactos",
        "param": "get_email",
        "default": False,
    },
    {
        "codigo": "cc",
        "label": "N.º CC",
        "grupo": "Números",
        "param": "get_cc",
        "default": False,
    },
    {
        "codigo": "id_fiscal",
        "label": "NIF",
        "grupo": "Números",
        "param": "get_id_fiscal",
        "default": False,
    },
    {
        "codigo": "seg_social",
        "label": "Seg. Social",
        "grupo": "Números",
        "param": "get_seg_social",
        "default": False,
    },
    {
        "codigo": "utente",
        "label": "Utente",
        "grupo": "Números",
        "param": "get_utente",
        "default": False,
    },
    {
        "codigo": "data_nascimento",
        "label": "Data Nascimento",
        "grupo": "Dados pessoais",
        "param": "get_data_nascimento",
        "default": False,
    },
    {
        "codigo": "aniversarios",
        "label": "Aniversários",
        "grupo": "Dados pessoais",
        "param": "get_aniversarios",
        "default": False,
    },
    {
        "codigo": "bim_cim",
        "label": "BIM/CIM",
        "grupo": "Validades",
        "param": "get_bim_cim",
        "default": False,
    },
    {
        "codigo": "adm",
        "label": "ADM",
        "grupo": "Validades",
        "param": "get_adm",
        "default": False,
    },
    {
        "codigo": "gmp_agpsp",
        "label": "GMP/AGPSP",
        "grupo": "Colocação",
        "param": "get_gmp_agpsp",
        "default": False,
    },
    {
        "codigo": "carta_conducao_militar",
        "label": "Carta Cond. Militar",
        "grupo": "Validades",
        "param": "get_carta_conducao_militar",
        "default": False,
    },
    {
        "codigo": "carta_conducao_civil",
        "label": "Carta Cond. Civil",
        "grupo": "Validades",
        "param": "get_carta_conducao_civil",
        "default": False,
    },
    {
        "codigo": "lista_cat_cartas_conducao",
        "label": "Categorias Carta",
        "grupo": "Cursos",
        "param": "get_lista_cat_cartas_conducao",
        "default": False,
    },
    {
        "codigo": "estatuto_trab_estudante",
        "label": "Trab./Estudante",
        "grupo": "Formação",
        "param": "get_estatuto_trab_estudante",
        "default": False,
    },
    {
        "codigo": "hab_literarias",
        "label": "Hab. Literárias",
        "grupo": "Formação",
        "param": "get_hab_literarias",
        "default": False,
    },
    {
        "codigo": "numero_descendentes",
        "label": "N.º de descendentes",
        "grupo": "Dados biográficos",
        "param": "get_numero_descendentes",
        "default": False,
    },
]


PESQUISAS_GERAIS_CONFIGS = {
    "rtm": {
        "titulo_unidade": "REGIMENTO DE TRANSMISSÕES",
        "subtitulo": "PESQUISA GERAL",
        "flags": {
            "rtm": 1,
            "ccs": 0,
            "compge": 0,
            "btm": 0,
            "btm_ccs": 0,
            "btm_ctm": 0,
            "btm_ctmap": 0,
        },
        "subunidades": ["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"],
    },
    "ccs": {
        "titulo_unidade": "REGIMENTO DE TRANSMISSÕES",
        "subtitulo": "COMPANHIA DE COMANDO E SERVIÇOS",
        "flags": {
            "rtm": 0,
            "ccs": 1,
            "compge": 0,
            "btm": 0,
            "btm_ccs": 0,
            "btm_ctm": 0,
            "btm_ctmap": 0,
        },
        "subunidades": ["CCS"],
    },
    "compge": {
        "titulo_unidade": "REGIMENTO DE TRANSMISSÕES",
        "subtitulo": "COMPANHIA DE GUERRA ELETRÓNICA",
        "flags": {
            "rtm": 0,
            "ccs": 0,
            "compge": 1,
            "btm": 0,
            "btm_ccs": 0,
            "btm_ctm": 0,
            "btm_ctmap": 0,
        },
        "subunidades": ["CompGE"],
    },
    "btm": {
        "titulo_unidade": "REGIMENTO DE TRANSMISSÕES",
        "subtitulo": "BATALHÃO DE TRANSMISSÕES",
        "flags": {
            "rtm": 0,
            "ccs": 0,
            "compge": 0,
            "btm": 1,
            "btm_ccs": 0,
            "btm_ctm": 0,
            "btm_ctmap": 0,
        },
        "subunidades": ["BTm/CCS", "BTm/CTm", "BTm/CTmAp"],
    },
    "btm_ccs": {
        "titulo_unidade": "REGIMENTO DE TRANSMISSÕES",
        "subtitulo": "COMPANHIA DE COMANDO E SERVIÇOS/BTM",
        "flags": {
            "rtm": 0,
            "ccs": 0,
            "compge": 0,
            "btm": 0,
            "btm_ccs": 1,
            "btm_ctm": 0,
            "btm_ctmap": 0,
        },
        "subunidades": ["BTm/CCS"],
    },
    "btm_ctm": {
        "titulo_unidade": "REGIMENTO DE TRANSMISSÕES",
        "subtitulo": "COMPANHIA DE TRANSMISSÕES",
        "flags": {
            "rtm": 0,
            "ccs": 0,
            "compge": 0,
            "btm": 0,
            "btm_ccs": 0,
            "btm_ctm": 1,
            "btm_ctmap": 0,
        },
        "subunidades": ["BTm/CTm"],
    },
    "btm_ctmap": {
        "titulo_unidade": "REGIMENTO DE TRANSMISSÕES",
        "subtitulo": "COMPANHIA DE TRANSMISSÕES DE APOIO",
        "flags": {
            "rtm": 0,
            "ccs": 0,
            "compge": 0,
            "btm": 0,
            "btm_ccs": 0,
            "btm_ctm": 0,
            "btm_ctmap": 1,
        },
        "subunidades": ["BTm/CTmAp"],
    },
}


# ==========================================================
# HELPERS
# ==========================================================

def _campo_ativo(request, param, default=False):
    """
    Verifica se uma checkbox está ativa no GET.
    Se não existir GET nenhum, usa os defaults para abrir logo com uma pesquisa limpa.
    """
    if not request.GET:
        return default

    valor = request.GET.get(param)
    return valor not in ["", None, "0", "false", "False"]


def _get_attr(obj, caminho, default=""):
    """
    Acesso seguro a objetos relacionados:
    _get_attr(pessoa, "user.pessoa_vinculada_identificacao.posto_abreviatura")
    """
    try:
        atual = obj
        for parte in caminho.split("."):
            atual = getattr(atual, parte)
            if atual is None:
                return default
        return atual if atual is not None else default
    except Exception:
        return default


def _txt(valor):
    if valor in [None, "None"]:
        return ""
    return str(valor)


def _data(valor):
    if not valor:
        return ""
    try:
        return valor.strftime("%d/%m/%Y")
    except Exception:
        return ""


def _sim_nao(valor):
    return "Sim" if valor else ""


def _validade(numero, validade):
    if not numero and not validade:
        return ""

    texto = ""

    if numero:
        texto += str(numero)

    if validade:
        texto += f" | Val.: {_data(validade)}"

    return texto


def _qualificacao(pessoa):
    identificacao = _get_attr(pessoa, "user.pessoa_vinculada_identificacao")
    carreira = _get_attr(pessoa, "user.pessoa_vinculada_carreira_qualificacao")

    categoria = _txt(_get_attr(identificacao, "categoria_militar.extenso"))
    forma = _txt(_get_attr(identificacao, "forma_prestacao_servico.abreviatura"))

    area_funcional = _txt(_get_attr(carreira, "area_funcional.extenso"))
    arma_servico = _txt(_get_attr(carreira, "arma_servico.abreviatura"))

    qualificacoes = [
        _get_attr(carreira, "qualificacao_oficial_qp"),
        _get_attr(carreira, "qualificacao_sargento_qp"),
        _get_attr(carreira, "qualificacao_praca_qp"),
        _get_attr(carreira, "qualificacao_oficial_rc_rv"),
        _get_attr(carreira, "qualificacao_sargento_rc_rv"),
        _get_attr(carreira, "qualificacao_praca_rc_rv"),
    ]

    partes = []

    if arma_servico:
        partes.append(f"Arma/Serviço: {arma_servico}")

    if area_funcional:
        partes.append(f"Área: {area_funcional}")

    for q in qualificacoes:
        if q:
            partes.append(str(q))

    if categoria or forma:
        cabecalho = " ".join([p for p in [categoria, forma] if p])
        if cabecalho:
            partes.insert(0, cabecalho)

    return "\n".join(partes)


def _funcao_organica(pessoa):
    """
    Como tens QOPCargoPostoPessoal no projeto, deixei esta função segura.
    Caso o related_name seja diferente, não rebenta.
    """
    possiveis = [
        "user.qop_cargo_posto_pessoal",
        "user.qop_cargo_posto_pessoal_set",
        "user.qopcargopostopessoal_set",
    ]

    funcoes = []

    for caminho in possiveis:
        rel = _get_attr(pessoa, caminho, None)

        if not rel:
            continue

        try:
            qs = rel.all()
            for item in qs:
                cargo = _get_attr(item, "cargo")
                if cargo:
                    funcoes.append(str(cargo))
        except Exception:
            try:
                funcoes.append(str(rel))
            except Exception:
                pass

    return "\n".join(sorted(set([f for f in funcoes if f])))


def _impedimentos(pessoa):
    impedimentos = []

    try:
        qs = pessoa.user.pessoa_vinculada_impedimento_funcao_cargo.all()
        hoje = timezone.now().date()

        for item in qs:
            data_inicio = item.data_inicio
            data_fim = item.data_fim

            if data_inicio and data_inicio > hoje:
                continue

            if data_fim and data_fim < hoje:
                continue

            if item.funcao:
                impedimentos.append(str(item.funcao))
    except Exception:
        pass

    return "\n".join(impedimentos)


def _categorias_cartas(pessoa):
    """Mostra os cursos assinalados como cartas/habilitações de viaturas."""
    cursos = {
        rel.curso.pk: rel.curso
        for rel in pessoa.user.pessoa_vinculada_cursos.all()
        if rel.curso and rel.curso.carta_curso_viaturas
    }
    ordenados = sorted(cursos.values(), key=lambda curso: (
        curso.ordenacao_carta_curso_viaturas is None,
        curso.ordenacao_carta_curso_viaturas or 0,
        curso.nome or "",
        curso.pk,
    ))
    return " | ".join(dict.fromkeys(designacao_carta(curso) for curso in ordenados))


def _estatuto_trab_estudante(pessoa):
    formacao = _get_attr(pessoa, "user.pessoa_vinculada_formacao_academica")

    partes = []

    if _get_attr(formacao, "estuda", False):
        partes.append("Estuda")

    if _get_attr(formacao, "estatuto_trabalhador_estudante", False):
        partes.append("Estatuto Trabalhador/Estudante")

    if _get_attr(formacao, "dispensa_horas", False):
        horas = _get_attr(formacao, "horas_pedidas")
        if horas:
            partes.append(f"Dispensa de horas: {horas} h")
        else:
            partes.append("Dispensa de horas")

    estabelecimento = _get_attr(formacao, "estabelecimento_ensino")
    curso = _get_attr(formacao, "curso")

    if estabelecimento:
        partes.append(f"Estabelecimento: {estabelecimento}")

    if curso:
        partes.append(f"Curso: {curso}")

    return "\n".join(partes)


def _foto_url(pessoa):
    foto = _get_attr(pessoa, "user.pessoa_vinculada_foto.foto")
    try:
        if foto:
            return foto.url
    except Exception:
        pass

    return ""


def _valor_coluna(pessoa, codigo):
    user = pessoa.user

    if codigo == "foto":
        return _foto_url(pessoa)

    if codigo == "nim":
        return _txt(_get_attr(pessoa, "user.username"))

    if codigo == "posto":
        return _txt(_get_attr(pessoa, "user.pessoa_vinculada_identificacao.posto_abreviatura"))

    if codigo == "nome":
        return _txt(_get_attr(pessoa, "nome"))

    if codigo == "nr_ordem":
        return _txt(_get_attr(pessoa, "user.pessoa_vinculada_identificacao.numero_ordem"))

    if codigo == "subunidade":
        return _txt(_get_attr(pessoa, "user.pessoa_vinculada_colocacao.subunidade.abreviatura_interna"))

    if codigo == "funcao_organica":
        return _funcao_organica(pessoa)

    if codigo == "impedimento":
        return _impedimentos(pessoa)

    if codigo == "regime":
        return _txt(_get_attr(pessoa, "user.pessoa_vinculada_identificacao.forma_prestacao_servico.abreviatura"))

    if codigo == "qualificacao":
        return _qualificacao(pessoa)

    if codigo == "morada":
        residencia = _get_attr(pessoa, "user.pessoa_vinculada_residencia")
        morada = _txt(_get_attr(residencia, "morada"))
        codigo_postal = ""

        try:
            codigo_postal = residencia.codigo_postal_formatado() or ""
        except Exception:
            codigo_postal = ""

        freguesia = _txt(_get_attr(residencia, "freguesia"))

        return "\n".join([p for p in [morada, codigo_postal, freguesia] if p])

    if codigo == "telemovel_telefone":
        contactos = _get_attr(pessoa, "user.pessoa_vinculada_contactos")
        telefone = _txt(_get_attr(contactos, "numero_telefone"))
        telemovel = _txt(_get_attr(contactos, "numero_telemovel"))

        partes = []

        if telefone:
            partes.append(f"Tel.: {telefone}")

        if telemovel:
            partes.append(f"Tlm.: {telemovel}")

        return "\n".join(partes)

    if codigo == "email":
        return _txt(_get_attr(pessoa, "user.pessoa_vinculada_contactos.email"))

    if codigo == "cc":
        outros = _get_attr(pessoa, "user.pessoa_vinculada_outros_dados")
        return _validade(
            _get_attr(outros, "numero_cartao_cidadao"),
            _get_attr(outros, "data_validade_cartao_cidadao"),
        )

    if codigo == "id_fiscal":
        return _txt(_get_attr(pessoa, "user.pessoa_vinculada_outros_dados.numero_identificacao_fiscal"))

    if codigo == "seg_social":
        return _txt(_get_attr(pessoa, "user.pessoa_vinculada_outros_dados.numero_seguranca_social"))

    if codigo == "utente":
        return _txt(_get_attr(pessoa, "user.pessoa_vinculada_outros_dados.numero_utente_saude"))

    if codigo == "data_nascimento":
        return _data(_get_attr(pessoa, "user.pessoa_vinculada_naturalidade.data_nascimento"))

    if codigo == "aniversarios":
        data_nascimento = _get_attr(pessoa, "user.pessoa_vinculada_naturalidade.data_nascimento")
        if not data_nascimento:
            return ""

        return data_nascimento.strftime("%d/%m")

    if codigo == "bim_cim":
        outros = _get_attr(pessoa, "user.pessoa_vinculada_outros_dados")
        bim = _get_attr(outros, "data_validade_bim")
        cim = _get_attr(outros, "data_validade_cim")

        partes = []

        if bim:
            partes.append(f"BIM Val.: {_data(bim)}")

        if cim:
            partes.append(f"CIM Val.: {_data(cim)}")

        return "\n".join(partes)

    if codigo == "adm":
        outros = _get_attr(pessoa, "user.pessoa_vinculada_outros_dados")
        return _validade(
            _get_attr(outros, "numero_adm"),
            _get_attr(outros, "data_validade_cartao_adm"),
        )

    if codigo == "gmp_agpsp":
        colocacao = _get_attr(pessoa, "user.pessoa_vinculada_colocacao")
        gmp = _txt(_get_attr(colocacao, "gmp"))
        agps = _txt(_get_attr(colocacao, "agps"))

        return "\n".join([p for p in [f"GMP: {gmp}" if gmp else "", f"AGPSP: {agps}" if agps else ""] if p])

    if codigo == "carta_conducao_militar":
        outros = _get_attr(pessoa, "user.pessoa_vinculada_outros_dados")
        return _validade(
            _get_attr(outros, "numero_carta_conducao_militar"),
            _get_attr(outros, "data_validade_carta_conducao_militar"),
        )

    if codigo == "carta_conducao_civil":
        outros = _get_attr(pessoa, "user.pessoa_vinculada_outros_dados")
        return _validade(
            _get_attr(outros, "numero_carta_conducao_civil"),
            _get_attr(outros, "data_validade_carta_conducao_civil"),
        )

    if codigo == "lista_cat_cartas_conducao":
        return _categorias_cartas(pessoa)

    if codigo == "estatuto_trab_estudante":
        return _estatuto_trab_estudante(pessoa)

    if codigo == "hab_literarias":
        return _txt(_get_attr(pessoa, "user.pessoa_vinculada_formacao_academica.habilitacoes_literarias"))

    if codigo == "numero_descendentes":
        return pessoa.numero_descendentes or ""

    return ""


def _colunas_ativas(request):
    colunas = []

    for coluna in PESQUISAS_GERAIS_COLUNAS:
        ativa = _campo_ativo(request, coluna["param"], coluna.get("default", False))

        coluna_contexto = coluna.copy()
        coluna_contexto["ativa"] = ativa

        if ativa:
            colunas.append(coluna_contexto)

    if not colunas:
        for coluna in PESQUISAS_GERAIS_COLUNAS:
            if coluna["codigo"] in ["nim", "posto", "nome", "subunidade"]:
                coluna_contexto = coluna.copy()
                coluna_contexto["ativa"] = True
                colunas.append(coluna_contexto)

    return colunas


def _colunas_por_grupo(request):
    grupos = {}

    for coluna in PESQUISAS_GERAIS_COLUNAS:
        coluna_contexto = coluna.copy()
        coluna_contexto["ativa"] = _campo_ativo(request, coluna["param"], coluna.get("default", False))

        grupo = coluna_contexto["grupo"]

        if grupo not in grupos:
            grupos[grupo] = []

        grupos[grupo].append(coluna_contexto)

    return grupos


def _query_base_pessoas(config):
    subunidades = config.get("subunidades", [])

    qs = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        & Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        & Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=subunidades)
        & (
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
            | Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido")
            | Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")
            | Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")
        )
    )

    qs = qs.select_related(
        "user",
        "user__pessoa_vinculada_identificacao",
        "user__pessoa_vinculada_identificacao__posto_categoria_civil",
        "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
        "user__pessoa_vinculada_identificacao__categoria_militar",
        "user__pessoa_vinculada_colocacao",
        "user__pessoa_vinculada_colocacao__subunidade",
        "user__pessoa_vinculada_colocacao__gmp",
        "user__pessoa_vinculada_colocacao__agps",
        "user__pessoa_vinculada_carreira_qualificacao",
        "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
        "user__pessoa_vinculada_carreira_qualificacao__area_funcional",
        "user__pessoa_vinculada_contactos",
        "user__pessoa_vinculada_residencia",
        "user__pessoa_vinculada_residencia__freguesia",
        "user__pessoa_vinculada_outros_dados",
        "user__pessoa_vinculada_naturalidade",
        "user__pessoa_vinculada_formacao_academica",
        "user__pessoa_vinculada_foto",
    ).prefetch_related(
        "user__pessoa_vinculada_impedimento_funcao_cargo",
        "user__pessoa_vinculada_cursos__curso",
    )

    return qs


def _linhas_pesquisa(pessoas, colunas):
    linhas = []

    for pessoa in pessoas:
        cells = []

        for coluna in colunas:
            cells.append({
                "codigo": coluna["codigo"],
                "label": coluna["label"],
                "tipo": coluna.get("tipo", "texto"),
                "valor": _valor_coluna(pessoa, coluna["codigo"]),
            })

        linhas.append({
            "pessoa": pessoa,
            "cells": cells,
        })

    return linhas

def _postos_visiveis_nos_filtros():
    """
    Devolve apenas os Postos/Categorias Civis configurados no model:
    PostosCategoriasCivisFiltros.

    Assim os filtros das pesquisas gerais não mostram todos os postos do sistema,
    mas apenas os que estiverem autorizados/configurados no admin.
    """
    qs = PostosCategoriasCivisFiltros.objects.prefetch_related(
        "postos_categorias_civis"
    ).first()

    if not qs:
        return PostosCategoriasCivis.objects.none()

    return qs.postos_categorias_civis.all().order_by("ordem")


def _aplicar_postos_visiveis_no_filter(pessoas_vinculadas_filter):
    """
    Aplica o queryset dos postos visíveis aos campos existentes no django-filter.

    Mantive os três nomes que já usavas no template antigo:
    - postos_categorias_civis
    - postos_categorias_civis_so_militares_btm
    - postos_categorias_civis_sub_sem_civis
    """
    postos_visiveis = _postos_visiveis_nos_filtros()

    campos_postos = [
        "postos_categorias_civis",
        "postos_categorias_civis_so_militares_btm",
        "postos_categorias_civis_sub_sem_civis",
    ]

    for campo in campos_postos:
        if campo in pessoas_vinculadas_filter.form.fields:
            pessoas_vinculadas_filter.form.fields[campo].queryset = postos_visiveis

    return pessoas_vinculadas_filter

def _agrupar_botoes_postos(filtro, flags):
    if flags.get("rtm") == 1 or flags.get("ccs") == 1:
        campo = "postos_categorias_civis"
    elif flags.get("btm") == 1 or flags.get("btm_ccs") == 1:
        campo = "postos_categorias_civis_so_militares_btm"
    else:
        campo = "postos_categorias_civis_sub_sem_civis"

    categorias = {"Oficial": 0, "Sargento": 1, "Praça": 2}
    categoria_por_posto = {
        posto_id: categorias[nome]
        for posto_id, nome in CategoriasMilitares.objects.filter(
            extenso__in=categorias
        ).values_list("postos_categorias_civis__id", "extenso")
    }
    grupos = [[] for _ in range(4)]
    for choice in filtro.form[campo]:
        posto_id = int(str(choice.data["value"]))
        grupos[categoria_por_posto.get(posto_id, 3)].append(choice)
    return [grupo for grupo in grupos if grupo]


def _pesquisas_geral_render(request, config_key):
    config = PESQUISAS_GERAIS_CONFIGS[config_key]

    momento_atual = timezone.now()
    agora = momento_atual.date()
    agora_mais_30_dias = agora + timedelta(days=30)

    qs_base = _query_base_pessoas(config)

    excluir_sem_descendentes = _campo_ativo(request, "excluir_sem_descendentes")
    if excluir_sem_descendentes:
        qs_base = qs_base.filter(Exists(
            PessoaVinculadaDescendentes.objects.filter(user_id=OuterRef("user_id"))
        ))

    excluir_situacoes_diarias = _campo_ativo(request, "excluir_situacoes_diarias")
    try:
        dias_exclusao = int(request.GET.get("dias_exclusao", DIAS_EXCLUSAO_PADRAO))
    except ValueError:
        dias_exclusao = DIAS_EXCLUSAO_PADRAO
    if not 0 <= dias_exclusao <= DIAS_EXCLUSAO_MAX:
        dias_exclusao = DIAS_EXCLUSAO_PADRAO

    if excluir_situacoes_diarias:
        situacoes_a_excluir = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            user_id=OuterRef("user_id"),
            situacao_diaria__isnull=False,
            anulado=False,
            data_hora_inicio__lte=momento_atual,
            data_hora_fim__gt=momento_atual,
        ).alias(
            duracao=F("data_hora_fim") - F("data_hora_inicio"),
        ).filter(
            duracao__gt=timedelta(days=dias_exclusao),
        )
        qs_base = qs_base.filter(~Exists(situacoes_a_excluir))

    aniversarios_ativo = _campo_ativo(request, "get_aniversarios", False)

    if aniversarios_ativo:
        qs_base = qs_base.order_by(
            "user__pessoa_vinculada_naturalidade__data_nascimento__month",
            "user__pessoa_vinculada_naturalidade__data_nascimento__day",
            "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa",
        )
    else:
        qs_base = qs_base.order_by(
            "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa",
            "user__pessoa_vinculada_identificacao__numero_ordem",
            "nome",
        )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(
        request.GET,
        queryset=qs_base
    )

    pessoas_vinculadas_filter = _aplicar_postos_visiveis_no_filter(
        pessoas_vinculadas_filter
    )

    colunas_ativas = _colunas_ativas(request)
    pessoas = pessoas_vinculadas_filter.qs
    if any(coluna["codigo"] == "numero_descendentes" for coluna in colunas_ativas):
        descendentes = (
            PessoaVinculadaDescendentes.objects.filter(user_id=OuterRef("user_id"))
            .order_by().values("user_id").annotate(total=Count("pk")).values("total")
        )
        pessoas = pessoas.annotate(numero_descendentes=Subquery(descendentes))
    linhas = _linhas_pesquisa(pessoas, colunas_ativas)

    funcoes_organicas = QOPCargoPostoPessoal.objects.all()

    context = {
        **config["flags"],

        "agora": agora,
        "agora_mais_30_dias": agora_mais_30_dias,

        "titulo_unidade": config["titulo_unidade"],
        "subtitulo": config["subtitulo"],

        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
        "excluir_situacoes_diarias": excluir_situacoes_diarias,
        "excluir_sem_descendentes": excluir_sem_descendentes,
        "dias_exclusao": dias_exclusao,
        "dias_exclusao_max": DIAS_EXCLUSAO_MAX,
        "grupos_postos_filtro": _agrupar_botoes_postos(pessoas_vinculadas_filter, config["flags"]),
        "funcoes_organicas": funcoes_organicas,

        "colunas_por_grupo": _colunas_por_grupo(request),
        "colunas_ativas": colunas_ativas,
        "linhas": linhas,

        "total_resultados": len(linhas),
        "total_colunas": len(colunas_ativas),

        "querystring_atual": request.GET.urlencode(),
    }

    return render(request, "gestao/pesquisas/geral/geral.html", context)


# ==========================================================
# VIEWS EXISTENTES
# ==========================================================

@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_geral, login_url="/acesso_negado/")
def pesquisas_geral_imprimir(request):
    return _pesquisas_geral_render(request, "rtm")


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_geral_ccs, login_url="/acesso_negado/")
def pesquisas_geral_ccs_imprimir(request):
    return _pesquisas_geral_render(request, "ccs")


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_geral_compge, login_url="/acesso_negado/")
def pesquisas_geral_compge_imprimir(request):
    return _pesquisas_geral_render(request, "compge")


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_geral_btm, login_url="/acesso_negado/")
def pesquisas_geral_btm_imprimir(request):
    return _pesquisas_geral_render(request, "btm")


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_geral_btm_ccs, login_url="/acesso_negado/")
def pesquisas_geral_btm_ccs_imprimir(request):
    return _pesquisas_geral_render(request, "btm_ccs")


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_geral_btm_ctm, login_url="/acesso_negado/")
def pesquisas_geral_btm_ctm_imprimir(request):
    return _pesquisas_geral_render(request, "btm_ctm")


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_geral_btm_ctmap, login_url="/acesso_negado/")
def pesquisas_geral_btm_ctmap_imprimir(request):
    return _pesquisas_geral_render(request, "btm_ctmap")
