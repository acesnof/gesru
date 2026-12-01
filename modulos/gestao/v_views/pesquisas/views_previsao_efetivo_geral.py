from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.filters import *
from modulos.permissoes import admin_pesquisas_previsao_efetivo_geral
from django.db.models import Q
from django.utils import timezone
from modulos.administracao.models import PostosCategoriasCivisFiltros, CategoriasMilitares
from modulos.pessoas.vinculadas.models import (
    PessoaVinculadaEscalasServico,
    PessoaVinculadaEscalasServicoDispensas,
)
from datetime import date, timedelta
import calendar


TEMPLATE_PREVISAO_GERAL = "gestao/pesquisas/previsao_efetivo/geral/previsao_efetivo_geral.html"


# ============================================================
# Helpers gerais
# ============================================================
def parametro_ativo(params, nome):
    """
    Verifica se um parâmetro GET/POST está ativo.

    No teu projeto, muitos filtros usam o padrão:
    - parâmetro existe e não está vazio = ativo;
    - parâmetro inexistente ou vazio = inativo.
    """
    valor = params.get(nome)
    return valor is not None and valor != ""


def normalizar_texto(valor):
    """
    Normaliza texto para comparações simples:
    - remove espaços antes/depois;
    - coloca em minúsculas;
    - remove acentuação.
    """
    import unicodedata

    if valor in [None, ""]:
        return ""

    texto = str(valor).strip().lower()
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(caracter for caracter in texto if not unicodedata.combining(caracter))
    return texto


def obter_tipo_situacao(situacao_diaria):
    """
    Devolve o texto a apresentar no title dos quadradinhos.

    Regra:
    - usa situacao_diaria.situacao como base;
    - junta situacao_diaria.tipo quando existir;
    - se não existir tipo, mostra apenas a situação.
    """
    if not situacao_diaria:
        return "Ausência"

    def limpar_valor(valor):
        if valor in [None, ""]:
            return ""

        texto = str(valor).strip()

        if texto.lower() in ["none", "null", "n/a", "-"]:
            return ""

        return texto

    situacao = limpar_valor(getattr(situacao_diaria, "situacao", None))
    tipo = limpar_valor(getattr(situacao_diaria, "tipo", None))

    if situacao and tipo:
        return f"{situacao} {tipo}"

    if situacao:
        return situacao

    if tipo:
        return tipo

    return str(situacao_diaria).strip() or "Ausência"


def obter_percentagens_minimas():
    """
    Lê as percentagens mínimas do model GestaoEfetivosPlaneamentoFeriasThresholds.

    Estas variáveis já eram usadas na Previsão Geral e são mantidas para compatibilidade
    com o template e com os cálculos/footers existentes.
    """
    thresholds = GestaoEfetivosPlaneamentoFeriasThresholds.objects.first()

    minimo_graduados = getattr(thresholds, "minimo_graduados", None) if thresholds else None
    minimo_pracas = getattr(thresholds, "minimo_pracas", None) if thresholds else None

    try:
        int_minimo_graduados = int(minimo_graduados) if minimo_graduados not in [None, ""] else 50
    except (TypeError, ValueError):
        int_minimo_graduados = 50

    try:
        int_minimo_pracas = int(minimo_pracas) if minimo_pracas not in [None, ""] else 70
    except (TypeError, ValueError):
        int_minimo_pracas = 70

    return {
        "minimo_graduados": minimo_graduados,
        "minimo_pracas": minimo_pracas,
        "int_minimo_graduados": int_minimo_graduados,
        "int_minimo_pracas": int_minimo_pracas,
    }


def obter_anos_meses_dias(params, hoje):
    """
    Constrói o contexto comum de ano, meses, dias, feriados e colspans.

    Regra mantida da Pesquisa Geral:
    - seleção máxima permitida no template: 2 meses;
    - por defeito abre Janeiro;
    - anos disponíveis: 2019 até 10 anos à frente do ano atual.
    """
    ano_atual = hoje.year
    ano_inicio_pesquisa = 2019
    ano_fim_pesquisa = ano_atual + 10
    anos = list(range(ano_inicio_pesquisa, ano_fim_pesquisa + 1))

    try:
        ano_selecionado = int(params.get("year", ano_atual))
    except (TypeError, ValueError):
        ano_selecionado = ano_atual

    if ano_selecionado < ano_inicio_pesquisa or ano_selecionado > ano_fim_pesquisa:
        ano_selecionado = ano_atual

    nomes_meses = {
        "01": "Janeiro",
        "02": "Fevereiro",
        "03": "Março",
        "04": "Abril",
        "05": "Maio",
        "06": "Junho",
        "07": "Julho",
        "08": "Agosto",
        "09": "Setembro",
        "10": "Outubro",
        "11": "Novembro",
        "12": "Dezembro",
    }

    meses_validos = [f"{i:02d}" for i in range(1, 13)]
    meses_selecionados = params.getlist("months")
    meses_selecionados = [str(m).zfill(2) for m in meses_selecionados if str(m).zfill(2) in meses_validos]

    if not meses_selecionados:
        meses_selecionados = ["01"]

    meses = []
    for numero, nome in nomes_meses.items():
        meses.append({
            "numero": numero,
            "nome": nome,
            "selecionado": numero in meses_selecionados,
        })

    dias = []
    meses_cabecalho = []

    for mes in meses_selecionados:
        max_dia = calendar.monthrange(ano_selecionado, int(mes))[1]
        dias_mes = [date(ano_selecionado, int(mes), dia) for dia in range(1, max_dia + 1)]
        dias.extend(dias_mes)

        meses_cabecalho.append({
            "numero": mes,
            "nome": nomes_meses.get(mes, mes),
            "colspan": len(dias_mes),
        })

    feriados = list(
        FeriadosGlobal.objects
        .filter(data__year=ano_selecionado)
        .values_list("data", flat=True)
    )

    bissexto = 1 if calendar.isleap(ano_selecionado) else 0
    total_dias_meses = sum(calendar.monthrange(ano_selecionado, int(mes))[1] for mes in meses_selecionados)
    tit_colspan = total_dias_meses + 1
    meses_label = ", ".join([nomes_meses.get(mes, mes) for mes in meses_selecionados])

    data_inicio_filtro = min(dias) if dias else date(ano_selecionado, 1, 1)
    data_fim_filtro = max(dias) if dias else date(ano_selecionado, 12, 31)

    return {
        "anos": anos,
        "ano_selecionado": ano_selecionado,
        "meses": meses,
        "meses_selecionados": meses_selecionados,
        "meses_cabecalho": meses_cabecalho,
        "meses_label": meses_label,
        "nomes_meses": nomes_meses,
        "dias": dias,
        "feriados": feriados,
        "bissexto": bissexto,
        "total_dias_meses": total_dias_meses,
        "tit_colspan": tit_colspan,
        "data_inicio_filtro": data_inicio_filtro,
        "data_fim_filtro": data_fim_filtro,
    }


# ============================================================
# Helpers: Postos / Categorias
# ============================================================
def obter_key_categoria_militar(categoria):
    """
    Devolve a key interna do grupo com base no extenso/abreviatura
    do model CategoriasMilitares.
    """
    texto = " ".join([
        normalizar_texto(getattr(categoria, "extenso", "")),
        normalizar_texto(getattr(categoria, "abreviatura", "")),
    ])

    if "oficial" in texto or "oficiais" in texto:
        return "oficiais"

    if "sargento" in texto or "sargentos" in texto:
        return "sargentos"

    if "praca" in texto or "pracas" in texto:
        return "pracas"

    return ""


def construir_contexto_postos_categorias_filtro(params):
    """
    Constrói o filtro dinâmico de Postos / Categorias.

    Regras:
    1. Só aparecem no filtro os postos/categorias escolhidos em PostosCategoriasCivisFiltros.
    2. A abreviatura usada é PostosCategoriasCivis.abreviatura.
    3. A ordenação usada é PostosCategoriasCivis.ordem.
    4. A divisão por Oficiais, Sargentos e Praças vem do model CategoriasMilitares.
    5. Se o posto/categoria não estiver em Oficiais, Sargentos ou Praças, entra em Civis.
    """
    grupos_postos_dict = {
        "oficiais": {"key": "oficiais", "titulo": "Oficiais", "classe": "text-danger", "postos": []},
        "sargentos": {"key": "sargentos", "titulo": "Sargentos", "classe": "text-navy", "postos": []},
        "pracas": {"key": "pracas", "titulo": "Praças", "classe": "text-warning", "postos": []},
        "civis": {"key": "civis", "titulo": "Civis", "classe": "text-success", "postos": []},
    }

    postos_filtro_config = PostosCategoriasCivisFiltros.objects.first()

    if postos_filtro_config:
        postos_visiveis_filtro = (
            postos_filtro_config.postos_categorias_civis
            .filter(abreviatura__isnull=False)
            .exclude(abreviatura="")
            .order_by("ordem", "id")
        )
    else:
        postos_visiveis_filtro = []

    mapa_posto_para_grupo_militar = {}

    categorias_militares = (
        CategoriasMilitares.objects
        .prefetch_related("postos_categorias_civis")
        .order_by("ordem", "id")
    )

    for categoria in categorias_militares:
        grupo_key = obter_key_categoria_militar(categoria)

        if grupo_key not in ["oficiais", "sargentos", "pracas"]:
            continue

        for posto_categoria_civil in categoria.postos_categorias_civis.all():
            mapa_posto_para_grupo_militar[posto_categoria_civil.id] = grupo_key

    postos_selecionados = []
    abreviaturas_por_grupo = {"oficiais": [], "sargentos": [], "pracas": [], "civis": []}

    for posto in postos_visiveis_filtro:
        abreviatura = (posto.abreviatura or "").strip()

        if not abreviatura:
            continue

        grupo_key = mapa_posto_para_grupo_militar.get(posto.id, "civis")

        if grupo_key not in ["oficiais", "sargentos", "pracas"]:
            grupo_key = "civis"

        param = f"get_posto_{posto.id}"
        selecionado = parametro_ativo(params, param)

        grupos_postos_dict[grupo_key]["postos"].append({
            "id": posto.id,
            "param": param,
            "abreviatura": abreviatura,
            "ordem": posto.ordem,
            "selecionado": selecionado,
        })

        abreviaturas_por_grupo[grupo_key].append(abreviatura)

        if selecionado:
            postos_selecionados.append(abreviatura)

    grupos_postos = []

    for key in ["oficiais", "sargentos", "pracas", "civis"]:
        grupo = grupos_postos_dict[key]

        if not grupo["postos"]:
            continue

        grupo["algum"] = any(posto["selecionado"] for posto in grupo["postos"])
        grupo["todos"] = all(posto["selecionado"] for posto in grupo["postos"])
        grupos_postos.append(grupo)

    oficiais_config = abreviaturas_por_grupo["oficiais"]
    sargentos_config = abreviaturas_por_grupo["sargentos"]
    pracas_config = abreviaturas_por_grupo["pracas"]
    civis_config = abreviaturas_por_grupo["civis"]

    contexto_postos = {
        "grupos_postos": grupos_postos,
        "postos_selecionados": postos_selecionados,
        "oficiais_config": oficiais_config,
        "sargentos_config": sargentos_config,
        "pracas_config": pracas_config,
        "civis_config": civis_config,
        "oficiais_ou": 1 if any(posto in postos_selecionados for posto in oficiais_config) else 0,
        "oficiais_e": 1 if oficiais_config and all(posto in postos_selecionados for posto in oficiais_config) else 0,
        "sargentos_ou": 1 if any(posto in postos_selecionados for posto in sargentos_config) else 0,
        "sargentos_e": 1 if sargentos_config and all(posto in postos_selecionados for posto in sargentos_config) else 0,
        "pracas_ou": 1 if any(posto in postos_selecionados for posto in pracas_config) else 0,
        "pracas_e": 1 if pracas_config and all(posto in postos_selecionados for posto in pracas_config) else 0,
        "civis_ou": 1 if any(posto in postos_selecionados for posto in civis_config) else 0,
        "civis_e": 1 if civis_config and all(posto in postos_selecionados for posto in civis_config) else 0,
    }

    variaveis_antigas = {
        "cor": "Cor" if "Cor" in postos_selecionados else "NCor",
        "tcor": "TCor" if "TCor" in postos_selecionados else "NTCor",
        "maj": "Maj" if "Maj" in postos_selecionados else "NMaj",
        "cap": "Cap" if "Cap" in postos_selecionados else "NCap",
        "ten": "Ten" if "Ten" in postos_selecionados else "NTen",
        "alf": "Alf" if "Alf" in postos_selecionados else "NAlf",
        "aspof": "AspOf" if "AspOf" in postos_selecionados else "NAspOf",
        "smor": "SMor" if "SMor" in postos_selecionados else "NSMor",
        "sch": "SCh" if "SCh" in postos_selecionados else "NSCh",
        "saj": "SAj" if "SAj" in postos_selecionados else "NSAj",
        "prsarg": "1Sarg" if "1Sarg" in postos_selecionados else "N1Sarg",
        "sesarg": "2Sarg" if "2Sarg" in postos_selecionados else "N2Sarg",
        "furr": "Furr" if "Furr" in postos_selecionados else "NFurr",
        "sefurr": "2Furr" if "2Furr" in postos_selecionados else "N2Furr",
        "cbmor": "CbMor" if "CbMor" in postos_selecionados else "NCbMor",
        "cbsec": "CbSec" if "CbSec" in postos_selecionados else "NCbSec",
        "cbadj": "CbAdj" if "CbAdj" in postos_selecionados else "NCbAdj",
        "prcb": "1Cb" if "1Cb" in postos_selecionados else "N1Cb",
        "secb": "2Cb" if "2Cb" in postos_selecionados else "N2Cb",
        "sold": "Sold" if "Sold" in postos_selecionados else "NSold",
        "asstec": "AssTec" if "AssTec" in postos_selecionados else "NAssTec",
        "assop": "AssOp" if "AssOp" in postos_selecionados else "NAssOp",
        "tia": "TIA" if "TIA" in postos_selecionados else "NTIA",
    }

    contexto_postos.update(variaveis_antigas)
    return contexto_postos


def construir_label_postos(grupos_postos):
    """
    Constrói o texto curto do cabeçalho com os postos selecionados.
    Quando o grupo inteiro está selecionado, mostra o nome do grupo.
    """
    postos_label_partes = []

    for grupo in grupos_postos:
        selecionados_grupo = [p["abreviatura"] for p in grupo["postos"] if p["selecionado"]]

        if selecionados_grupo and len(selecionados_grupo) == len(grupo["postos"]):
            postos_label_partes.append(grupo["titulo"])
        elif selecionados_grupo:
            postos_label_partes.extend(selecionados_grupo)

    return ", ".join(postos_label_partes) if postos_label_partes else "Sem postos/categorias selecionados"


# ============================================================
# Helpers: Subunidades / Impedimentos / Qualificações
# ============================================================
def construir_contexto_subunidades(params):
    """
    Constrói o filtro das subunidades e mantém as variáveis antigas
    usadas pelo código/template.
    """
    subunidades_config = [
        ("get_ccs", "CCS", "CCS"),
        ("get_compge", "CompGE", "CompGE"),
        ("get_ccs_btm", "BTm/CCS", "CCS/BTm"),
        ("get_ctm", "BTm/CTm", "CTm"),
        ("get_ctmap", "BTm/CTmAp", "CTmAp"),
    ]

    subunidades = []
    subunidades_selecionadas = []

    for param, valor, label in subunidades_config:
        selecionado = parametro_ativo(params, param)

        subunidades.append({
            "param": param,
            "valor": valor,
            "label": label,
            "selecionado": selecionado,
        })

        if selecionado:
            subunidades_selecionadas.append(valor)

    ccs = "CCS" if "CCS" in subunidades_selecionadas else "NCCS"
    compge = "CompGE" if "CompGE" in subunidades_selecionadas else "NCompGE"
    ccs_btm = "BTm/CCS" if "BTm/CCS" in subunidades_selecionadas else "NBTm/CCS"
    ctm = "BTm/CTm" if "BTm/CTm" in subunidades_selecionadas else "NBTm/CTm"
    ctmap = "BTm/CTmAp" if "BTm/CTmAp" in subunidades_selecionadas else "NBTm/CTmAp"

    get_org_sim = params.get("get_org_sim")
    get_org_nao = params.get("get_org_nao")

    if get_org_nao != "" and get_org_nao is not None:
        if ccs == "CCS" or ccs_btm == "BTm/CCS":
            organico_sim = True
            organico_nao = True
        elif compge == "CompGE" or ctm == "BTm/CTm" or ctmap == "BTm/CTmAp":
            organico_sim = True
            organico_nao = True
        else:
            organico_sim = True
            organico_nao = False
    else:
        if get_org_sim != "" and get_org_sim is not None:
            organico_sim = False
            organico_nao = False
        else:
            organico_sim = True
            organico_nao = False

    subunidades_label = ", ".join([
        sub["label"] for sub in subunidades if sub["selecionado"]
    ]) if subunidades_selecionadas else "Sem subunidades selecionadas"

    if organico_sim is False and organico_nao is False:
        organico_label = "Orgânico"
    elif organico_sim is True and organico_nao is True:
        organico_label = "Não Orgânico"
    else:
        organico_label = "Geral"

    return {
        "subunidades": subunidades,
        "subunidades_selecionadas": subunidades_selecionadas,
        "subunidades_label": subunidades_label,
        "ccs": ccs,
        "compge": compge,
        "ccs_btm": ccs_btm,
        "ctm": ctm,
        "ctmap": ctmap,
        "organico_sim": organico_sim,
        "organico_nao": organico_nao,
        "organico_label": organico_label,
    }


def construir_contexto_impedimentos(params):
    """
    Constrói o filtro de Impedimentos igual ao usado na Previsão de Férias.

    Existem dois tipos de filtro:
    - dependência da função;
    - nome da função.
    """
    impedimentos_config = [
        {"param": "get_secpes", "valor": "SecPes", "label": "Secção Pessoal", "tipo": "dependencia"},
        {"param": "get_sois", "valor": "SOIS", "label": "SOIS", "tipo": "dependencia"},
        {"param": "get_seclog", "valor": "SecLog", "label": "Secção Logística", "tipo": "dependencia"},
        {"param": "get_secform", "valor": "SecForm", "label": "Secção Formação", "tipo": "dependencia"},
        {"param": "get_secrcmd", "valor": "Secretaria de Comando", "label": "Secretaria Comando", "tipo": "funcao"},
        {"param": "get_subsecfin", "valor": "SubSecção Financeira", "label": "SubSecção Financeira", "tipo": "funcao"},
        {"param": "get_scsi", "valor": "Secção Informática - SCSI", "label": "Secção Informática", "tipo": "funcao"},
        {"param": "get_unisaude", "valor": "Unidade de Saúde", "label": "Unidade Saúde", "tipo": "funcao"},
        {"param": "get_secalim", "valor": "Secção de Alimentação", "label": "Secção Alimentação", "tipo": "funcao"},
        {"param": "get_secobras", "valor": "Secção de Conservação e Obras", "label": "Secção Obras", "tipo": "funcao"},
        {"param": "get_ofauto", "valor": "Oficinas Auto", "label": "Oficinas Auto", "tipo": "funcao"},
        {"param": "get_pqautoun", "valor": "Parque Auto Un", "label": "Parque Auto Un", "tipo": "funcao"},
    ]

    impedimentos = []
    impedimentos_dependencia_selecionados = []
    impedimentos_funcao_selecionados = []
    impedimentos_labels_selecionados = []

    for item in impedimentos_config:
        selecionado = parametro_ativo(params, item["param"])

        if selecionado:
            impedimentos_labels_selecionados.append(item["label"])

            if item["tipo"] == "dependencia":
                impedimentos_dependencia_selecionados.append(item["valor"])
            else:
                impedimentos_funcao_selecionados.append(item["valor"])

        impedimentos.append({
            "param": item["param"],
            "valor": item["valor"],
            "label": item["label"],
            "tipo": item["tipo"],
            "selecionado": selecionado,
        })

    impedimentos_label = ", ".join(impedimentos_labels_selecionados) if impedimentos_labels_selecionados else "Sem impedimentos selecionados"

    return {
        "impedimentos": impedimentos,
        "impedimentos_dependencia_selecionados": impedimentos_dependencia_selecionados,
        "impedimentos_funcao_selecionados": impedimentos_funcao_selecionados,
        "impedimentos_labels_selecionados": impedimentos_labels_selecionados,
        "impedimentos_label": impedimentos_label,
        "secpes": "SecPes" if "SecPes" in impedimentos_dependencia_selecionados else "NSecPes",
        "sois": "SOIS" if "SOIS" in impedimentos_dependencia_selecionados else "NSOIS",
        "seclog": "SecLog" if "SecLog" in impedimentos_dependencia_selecionados else "NSecLog",
        "secform": "SecForm" if "SecForm" in impedimentos_dependencia_selecionados else "NSecForm",
        "secrcmd": "Secretaria de Comando" if "Secretaria de Comando" in impedimentos_funcao_selecionados else "NSecretaria de Comando",
        "subsecfin": "SubSecção Financeira" if "SubSecção Financeira" in impedimentos_funcao_selecionados else "NSubSecção Financeira",
        "scsi": "Secção Informática - SCSI" if "Secção Informática - SCSI" in impedimentos_funcao_selecionados else "NSecção Informática - SCSI",
        "unisaude": "Unidade de Saúde" if "Unidade de Saúde" in impedimentos_funcao_selecionados else "NUnidade de Saúde",
        "secalim": "Secção de Alimentação" if "Secção de Alimentação" in impedimentos_funcao_selecionados else "NSecção de Alimentação",
        "secobras": "Secção de Conservação e Obras" if "Secção de Conservação e Obras" in impedimentos_funcao_selecionados else "NSecção de Conservação e Obras",
        "ofauto": "Oficinas Auto" if "Oficinas Auto" in impedimentos_funcao_selecionados else "NOficinas Auto",
        "pqautoun": "Parque Auto Un" if "Parque Auto Un" in impedimentos_funcao_selecionados else "NParque Auto Un",
    }


def construir_contexto_qualificacoes(params):
    """
    Constrói o filtro de qualificação da Pesquisa Geral.

    Mantive este filtro também nas vistas de Impedimentos, porque faz parte da Pesquisa Geral.
    Nas vistas de Serviço Interno/Externo ele não aparece, porque a seleção é feita pela escala.
    """
    qualificacao = params.get("get_qualificacao", "")

    if qualificacao is None:
        qualificacao = ""

    qualificacao = str(qualificacao).strip()

    return {
        "qualificacao": qualificacao,
        "qualificacao_label": qualificacao if qualificacao else "Todas as qualificações",
        "qualif_ofi_qp": QualificacoesOficiaisQP.objects.all(),
        "qualif_sar_qp": QualificacoesSargentosQP.objects.all(),
        "qualif_pra_qp": QualificacoesPracasQP.objects.all(),
        "qualif_ofi_rv_rc": QualificacoesOficiaisRCRV.objects.all(),
        "qualif_sar_rv_rc": QualificacoesSargentosRCRV.objects.all(),
        "qualif_pra_rv_rc": QualificacoesPracasRCRV.objects.all(),
    }


def construir_filtro_qualificacao(qualificacao):
    """
    Devolve o Q() da qualificação selecionada.
    Se não houver qualificação selecionada, devolve Q() sem efeito.
    """
    if not qualificacao:
        return Q()

    return (
        Q(pessoa_vinculada_carreira_qualificacao__qualificacao_oficial_qp__extenso=qualificacao) |
        Q(pessoa_vinculada_carreira_qualificacao__qualificacao_sargento_qp__extenso=qualificacao) |
        Q(pessoa_vinculada_carreira_qualificacao__qualificacao_praca_qp__extenso=qualificacao) |
        Q(pessoa_vinculada_carreira_qualificacao__qualificacao_oficial_rc_rv__extenso=qualificacao) |
        Q(pessoa_vinculada_carreira_qualificacao__qualificacao_sargento_rc_rv__extenso=qualificacao) |
        Q(pessoa_vinculada_carreira_qualificacao__qualificacao_praca_rc_rv__extenso=qualificacao)
    )


# ============================================================
# Helpers: ausências da Pesquisa Geral
# ============================================================
def preencher_dados_previsao_geral(
        pessoas, dias, data_inicio_filtro, data_fim_filtro,
        marcar_dia_inicio_ao_fim_do_dia=False,
        mostrar_horas_reais_no_title=False,
        marcar_intervalo_inclusivo=False,
        incluir_situacoes_servico=False,
        marcar_dia_anterior_antes_das_0930=False):
    """
    Preenche os dados da tabela da Pesquisa Geral.

    Esta é a regra central da Pesquisa Geral:
    - mostra todas as situações não-presentes;
    - ignora registos anulados;
    - ignora registos transitados;
    - exclui situações cuja situacao_diaria.presente seja "True".

    Também mantém a lógica antiga do início ao fim do dia:
    - se começa às 14h/14h30/15h/15h30/16h/16h30/17h, não marca o primeiro dia,
      exceto se a situação começa e acaba no mesmo dia.
    """
    dados = {}
    periodos_por_dia = {}

    for pessoa in pessoas:
        dados[pessoa] = []
        periodos_por_dia[pessoa] = {}

        filtro_situacoes = Q(situacao_diaria__presente=False)
        if incluir_situacoes_servico:
            filtro_situacoes |= Q(situacao_diaria__situacao="Serviço")

        periodos = (
            PessoaVinculadaSituacaoDiariaIndividual.objects
            .filter(
                Q(user=pessoa) &
                Q(data_hora_inicio__date__lte=data_fim_filtro) &
                Q(data_hora_fim__date__gte=data_inicio_filtro) &
                Q(anulado=False) &
                Q(transitar=False) &
                filtro_situacoes
            )
            .select_related("artigo", "situacao_diaria")
            .order_by("data_hora_inicio", "data_hora_fim")
        )

        for periodo in periodos:
            inicio_data_hora = periodo.data_hora_inicio
            fim_data_hora = periodo.data_hora_fim

            if mostrar_horas_reais_no_title:
                if timezone.is_aware(inicio_data_hora):
                    inicio_data_hora = timezone.localtime(inicio_data_hora)
                if timezone.is_aware(fim_data_hora):
                    fim_data_hora = timezone.localtime(fim_data_hora)

            inicio = inicio_data_hora.date()
            fim_real = fim_data_hora.date()
            mesmo_dia = inicio == fim_real
            inicio_marcacao = inicio
            if (
                    marcar_dia_anterior_antes_das_0930 and
                    (inicio_data_hora.hour, inicio_data_hora.minute) < (9, 30)
            ):
                inicio_marcacao -= timedelta(days=1)

            if mesmo_dia:
                fim_title = fim_real
            else:
                fim_title = fim_real - timedelta(days=1)

                if fim_title < inicio:
                    fim_title = fim_real

            if (
                    periodo.artigo and
                    periodo.artigo.observacoes and
                    "toque de ordem do dia útil anterior" in periodo.artigo.observacoes.lower() and
                    not periodo.continuacao_licenca and
                    not mesmo_dia
            ):
                inicio_title = inicio + timedelta(days=1)
            else:
                inicio_title = inicio

            tipo_licenca = obter_tipo_situacao(periodo.situacao_diaria)
            situacao_nome = getattr(periodo.situacao_diaria, "situacao", "") or ""
            situacao_tipo = getattr(periodo.situacao_diaria, "tipo", "") or ""
            codigo_situacao = getattr(periodo.situacao_diaria, "codigo_situacao", "") or ""
            codigo_artigo = getattr(periodo.artigo, "codigo_artigo", "") or ""
            tipo_artigo = getattr(periodo.artigo, "tipo", "") or ""

            codigos_ferias = {"FAAM", "ACTM", "FACM", "FTSM", "FAAC", "FACC", "FTSC"}
            if situacao_nome == "Serviço":
                classe_css, abreviatura = "servico", "S"
            elif codigo_artigo in codigos_ferias:
                classe_css, abreviatura = "lpf", "LPF"
            elif situacao_nome == "Licença":
                classe_css, abreviatura = "lic", "LIC"
            elif situacao_nome == "Diligência" and situacao_tipo == "FND":
                classe_css, abreviatura = "fnd", "FND"
            elif situacao_nome == "Guia de Marcha" or codigo_situacao in {"DL02", "DL03"}:
                classe_css, abreviatura = "dgm", "DGM"
            elif (
                    situacao_nome == "CIT" or
                    codigo_artigo in {"CITAPF", "CITPAD1"} or
                    tipo_artigo == "CIT" or
                    codigo_situacao in {"CO02", "BH01"}
            ):
                classe_css, abreviatura = "cbh", "CBH"
            else:
                classe_css, abreviatura = "outro", ""

            if mostrar_horas_reais_no_title:
                descricao_partes = []
                if periodo.situacao_diaria:
                    for campo in ("situacao", "tipo", "observacoes"):
                        valor = getattr(periodo.situacao_diaria, campo, None)
                        if valor and str(valor).strip() not in descricao_partes:
                            descricao_partes.append(str(valor).strip())

                descricao = " - ".join(descricao_partes) or tipo_licenca
                title_periodo = (
                    f"{descricao} - De "
                    f"{inicio_data_hora.strftime('%d/%m/%Y %H:%M')} até "
                    f"{fim_data_hora.strftime('%d/%m/%Y %H:%M')}"
                )
            else:
                title_periodo = f"{tipo_licenca} - De {inicio_title.strftime('%d/%m/%Y')} até {fim_title.strftime('%d/%m/%Y')}"

            comeca_ao_fim_do_dia = (
                    inicio_data_hora.hour == 14 and inicio_data_hora.minute in [0, 30] or
                    inicio_data_hora.hour == 15 and inicio_data_hora.minute in [0, 30] or
                    inicio_data_hora.hour == 16 and inicio_data_hora.minute in [0, 30] or
                    inicio_data_hora.hour == 17 and inicio_data_hora.minute == 0
            )

            for dia in dias:
                marcar_dia = False

                if marcar_intervalo_inclusivo and inicio_marcacao <= dia <= fim_real:
                    marcar_dia = True
                elif inicio == dia:
                    if mesmo_dia:
                        marcar_dia = True
                    elif marcar_dia_inicio_ao_fim_do_dia or not comeca_ao_fim_do_dia:
                        marcar_dia = True
                elif inicio < dia < fim_real:
                    marcar_dia = True

                if marcar_dia and dia not in dados[pessoa]:
                    dados[pessoa].append(dia)

                if inicio_marcacao <= dia <= fim_real:
                    novo_periodo = {
                        "inicio_ajustado": inicio_title,
                        "fim_ajustado": fim_title,
                        "codigo": periodo.artigo.codigo_artigo if periodo.artigo else "",
                        "tipo": periodo.situacao_diaria.tipo if periodo.situacao_diaria else "",
                        "tipo_licenca": tipo_licenca,
                        "title_periodo": title_periodo,
                        "classe_css": classe_css,
                        "abreviatura": abreviatura,
                        "e_servico": bool(
                            periodo.situacao_diaria and
                            periodo.situacao_diaria.situacao == "Serviço"
                        ),
                        "mesmo_dia": mesmo_dia,
                        "prioridade_title": 2 if mesmo_dia else 1,
                    }

                    periodo_existente = periodos_por_dia[pessoa].get(dia)

                    if (
                            not periodo_existente or
                            novo_periodo["prioridade_title"] >= periodo_existente.get("prioridade_title", 0)
                    ):
                        periodos_por_dia[pessoa][dia] = novo_periodo

    return dados, periodos_por_dia


def construir_contexto_base_previsao(params, hoje):
    """
    Contexto comum às 4 vistas da Pesquisa Geral.
    """
    contexto = {}
    contexto.update(obter_percentagens_minimas())
    contexto.update(obter_anos_meses_dias(params, hoje))
    contexto.update(construir_contexto_qualificacoes(params))

    contexto["hoje"] = hoje
    return contexto


def construir_contexto_comum_final(contexto, dados, periodos_por_dia, tem_filtros_base, total_pessoas, tipo_vista, titulo_pagina):
    """
    Junta os dados finais que todas as views enviam para o template.
    """
    contexto.update({
        "dados": dados,
        "periodos_por_dia": periodos_por_dia,
        "total_pessoas": total_pessoas,
        "tem_filtros_base": tem_filtros_base,
        "tipo_vista": tipo_vista,
        "titulo_pagina": titulo_pagina,
    })

    return contexto


# ============================================================
# View 1: Pesquisa Geral - Geral
# ============================================================
@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_previsao_efetivo_geral, login_url='/acesso_negado/')
def previsao_efetivo_geral_imprimir(request):
    """
    Pesquisa Geral - Geral.

    Mostra todas as situações não-presentes para os postos/categorias e subunidades selecionados.
    """
    params = request.POST if request.method == "POST" else request.GET
    hoje = date.today()

    contexto = construir_contexto_base_previsao(params, hoje)
    contexto_postos = construir_contexto_postos_categorias_filtro(params)
    contexto_subunidades = construir_contexto_subunidades(params)

    contexto.update(contexto_postos)
    contexto.update(contexto_subunidades)

    postos_selecionados = contexto_postos["postos_selecionados"]
    subunidades_selecionadas = contexto_subunidades["subunidades_selecionadas"]
    qualificacao = contexto["qualificacao"]

    contexto["postos_label"] = construir_label_postos(contexto_postos["grupos_postos"])

    tem_filtros_base = bool(
        postos_selecionados and
        subunidades_selecionadas and
        len(contexto["meses_selecionados"]) <= 2
    )

    pessoas = User.objects.none()

    if tem_filtros_base:
        pessoas = (
            User.objects
            .filter(
                Q(pessoa_vinculada__conta_administrativa=False) &
                Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
                (
                        Q(pessoa_vinculada_colocacao__cmd_seccmd=contexto_subunidades["organico_sim"]) |
                        Q(pessoa_vinculada_colocacao__cmd_seccmd=contexto_subunidades["organico_nao"])
                ) &
                Q(pessoa_vinculada_colocacao__subunidade__abreviatura__in=subunidades_selecionadas) &
                Q(pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura__in=postos_selecionados) &
                construir_filtro_qualificacao(qualificacao) &
                (
                        Q(pessoa_vinculada_identificacao__em_formacao__isnull=True) |
                        Q(pessoa_vinculada_identificacao__em_formacao=False)
                )
            )
            .select_related(
                "pessoa_vinculada",
                "pessoa_vinculada_identificacao",
                "pessoa_vinculada_identificacao__posto_categoria_civil",
                "pessoa_vinculada_colocacao",
                "pessoa_vinculada_colocacao__subunidade",
            )
            .distinct()
            .order_by("pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
        )

    dados, periodos_por_dia = preencher_dados_previsao_geral(
        pessoas,
        contexto["dias"],
        contexto["data_inicio_filtro"],
        contexto["data_fim_filtro"],
    )

    contexto = construir_contexto_comum_final(
        contexto=contexto,
        dados=dados,
        periodos_por_dia=periodos_por_dia,
        tem_filtros_base=tem_filtros_base,
        total_pessoas=len(dados),
        tipo_vista="geral",
        titulo_pagina="Previsão do Efetivo",
    )

    return render(request, TEMPLATE_PREVISAO_GERAL, contexto)


# ============================================================
# View 2: Pesquisa Geral - Impedimentos
# ============================================================
@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_previsao_efetivo_geral, login_url='/acesso_negado/')
def previsao_efetivo_geral_impedimentos_imprimir(request):
    """
    Pesquisa Geral - Impedimentos.

    Igual à vista Geral da Pesquisa Geral, mas troca o filtro de Subunidades/Orgânico
    pelo filtro de Impedimentos. Continua a mostrar todas as situações não-presentes.
    """
    params = request.POST if request.method == "POST" else request.GET
    hoje = date.today()

    contexto = construir_contexto_base_previsao(params, hoje)
    contexto_postos = construir_contexto_postos_categorias_filtro(params)
    contexto_impedimentos = construir_contexto_impedimentos(params)

    contexto.update(contexto_postos)
    contexto.update(contexto_impedimentos)

    postos_selecionados = contexto_postos["postos_selecionados"]
    impedimentos_dependencia_selecionados = contexto_impedimentos["impedimentos_dependencia_selecionados"]
    impedimentos_funcao_selecionados = contexto_impedimentos["impedimentos_funcao_selecionados"]
    qualificacao = contexto["qualificacao"]

    contexto["postos_label"] = construir_label_postos(contexto_postos["grupos_postos"])

    tem_filtros_base = bool(
        postos_selecionados and
        (impedimentos_dependencia_selecionados or impedimentos_funcao_selecionados) and
        len(contexto["meses_selecionados"]) <= 2
    )

    pessoas = User.objects.none()

    if tem_filtros_base:
        filtro_impedimentos = Q()

        if impedimentos_dependencia_selecionados:
            filtro_impedimentos |= Q(
                pessoa_vinculada_impedimento_funcao_cargo__funcao__dependencia__nome__in=impedimentos_dependencia_selecionados
            )

        if impedimentos_funcao_selecionados:
            filtro_impedimentos |= Q(
                pessoa_vinculada_impedimento_funcao_cargo__funcao__nome__in=impedimentos_funcao_selecionados
            )

        pessoas = (
            User.objects
            .filter(
                Q(pessoa_vinculada__conta_administrativa=False) &
                Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
                Q(pessoa_vinculada_colocacao__subunidade__abreviatura__in=["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"]) &
                Q(pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura__in=postos_selecionados) &
                filtro_impedimentos &
                construir_filtro_qualificacao(qualificacao) &
                (
                        Q(pessoa_vinculada_identificacao__em_formacao__isnull=True) |
                        Q(pessoa_vinculada_identificacao__em_formacao=False)
                )
            )
            .select_related(
                "pessoa_vinculada",
                "pessoa_vinculada_identificacao",
                "pessoa_vinculada_identificacao__posto_categoria_civil",
                "pessoa_vinculada_colocacao",
                "pessoa_vinculada_colocacao__subunidade",
            )
            .distinct()
            .order_by("pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
        )

    dados, periodos_por_dia = preencher_dados_previsao_geral(
        pessoas,
        contexto["dias"],
        contexto["data_inicio_filtro"],
        contexto["data_fim_filtro"],
    )

    contexto = construir_contexto_comum_final(
        contexto=contexto,
        dados=dados,
        periodos_por_dia=periodos_por_dia,
        tem_filtros_base=tem_filtros_base,
        total_pessoas=len(dados),
        tipo_vista="impedimentos",
        titulo_pagina="Previsão do Efetivo - Impedimentos",
    )

    return render(request, TEMPLATE_PREVISAO_GERAL, contexto)


# ============================================================
# Helper das views de Serviço Interno / Serviço Externo
# ============================================================
def previsao_efetivo_geral_servico_imprimir(
        request, tipo_servico_nome, tipo_vista, titulo_pagina,
        template_previsao=TEMPLATE_PREVISAO_GERAL,
        marcar_dia_inicio_ao_fim_do_dia=False,
        mostrar_horas_reais_no_title=False,
        marcar_intervalo_inclusivo=False,
        incluir_situacoes_servico=False,
        marcar_dia_anterior_antes_das_0930=False,
        incluir_dispensas_escala=False):
    """
    Base comum para:
    - Pesquisa Geral - Serviço Interno;
    - Pesquisa Geral - Serviço Externo.

    A seleção é feita por uma escala ativa. Depois são listadas as pessoas vinculadas
    a essa escala e marcadas todas as situações não-presentes no período escolhido.
    """
    params = request.POST if request.method == "POST" else request.GET
    hoje = date.today()

    contexto = construir_contexto_base_previsao(params, hoje)

    escalas_disponiveis = (
        EscalasServico.objects
        .filter(ativa=True, tipo_servico__nome=tipo_servico_nome)
        .order_by("ordem", "nome")
    )

    escala_selecionada_id_raw = params.get("escala_selecionada")
    escala_selecionada_id = None
    escala_selecionada = None

    if escala_selecionada_id_raw:
        try:
            escala_selecionada_id = int(escala_selecionada_id_raw)
            escala_selecionada = escalas_disponiveis.filter(id=escala_selecionada_id).first()
        except (TypeError, ValueError):
            escala_selecionada_id = None
            escala_selecionada = None

    escala_foi_filtrada = escala_selecionada is not None
    escala_label = escala_selecionada.nome if escala_selecionada else "Sem escala selecionada"

    escala_nome_normalizado = escala_label.lower()
    if any(palavra in escala_nome_normalizado for palavra in ["praça", "praças", "cabo", "cabos", "sold", "soldado"]):
        minimo_percentagem = contexto["int_minimo_pracas"]
    else:
        minimo_percentagem = contexto["int_minimo_graduados"]

    vinculacoes = []
    pessoas = []

    if escala_selecionada:
        vinculacoes = (
            PessoaVinculadaEscalasServico.objects
            .filter(
                escala_servico=escala_selecionada,
                data_inicio__lte=hoje,
            )
            .filter(Q(data_fim__gte=hoje) | Q(data_fim__isnull=True))
            .select_related(
                "pessoa_vinculada",
                "pessoa_vinculada__user",
                "pessoa_vinculada__user__pessoa_vinculada",
                "pessoa_vinculada__user__pessoa_vinculada_identificacao",
                "pessoa_vinculada__user__pessoa_vinculada_identificacao__posto_categoria_civil",
                "pessoa_vinculada__user__pessoa_vinculada_colocacao",
                "pessoa_vinculada__user__pessoa_vinculada_colocacao__subunidade",
            )
        )

        for vinculo in vinculacoes:
            if vinculo.pessoa_vinculada and hasattr(vinculo.pessoa_vinculada, "user") and vinculo.pessoa_vinculada.user:
                user = vinculo.pessoa_vinculada.user

                identificacao = getattr(user, "pessoa_vinculada_identificacao", None)

                if identificacao and getattr(identificacao, "situacao_atual", None):
                    if identificacao.situacao_atual.situacao_atual != "Ativo":
                        continue

                if identificacao and getattr(identificacao, "em_formacao", None) is True:
                    continue

                pessoas.append(user)

        pessoas = sorted(
            pessoas,
            key=lambda u: getattr(
                getattr(u, "pessoa_vinculada_identificacao", None),
                "codigo_antiguidade_relativa",
                999999,
            ) or 999999,
        )

    dados, periodos_por_dia = preencher_dados_previsao_geral(
        pessoas,
        contexto["dias"],
        contexto["data_inicio_filtro"],
        contexto["data_fim_filtro"],
        marcar_dia_inicio_ao_fim_do_dia=marcar_dia_inicio_ao_fim_do_dia,
        mostrar_horas_reais_no_title=mostrar_horas_reais_no_title,
        marcar_intervalo_inclusivo=marcar_intervalo_inclusivo,
        incluir_situacoes_servico=incluir_situacoes_servico,
        marcar_dia_anterior_antes_das_0930=marcar_dia_anterior_antes_das_0930,
    )

    if incluir_dispensas_escala and vinculacoes:
        vinculos_por_id = {vinculo.pk: vinculo for vinculo in vinculacoes}
        dispensas = (
            PessoaVinculadaEscalasServicoDispensas.objects
            .filter(
                escalamento_id__in=vinculos_por_id,
                dispensa_data_inicio__lte=contexto["data_fim_filtro"],
                dispensa_data_fim__gte=contexto["data_inicio_filtro"],
            )
            .select_related("escalamento", "escalamento__pessoa_vinculada")
            .order_by("dispensa_data_inicio", "dispensa_data_fim")
        )
        dias_visiveis = set(contexto["dias"])
        for dispensa in dispensas:
            vinculo = vinculos_por_id[dispensa.escalamento_id]
            pessoa = vinculo.pessoa_vinculada.user
            if pessoa not in dados:
                continue

            inicio_dispensa = dispensa.dispensa_data_inicio
            fim_dispensa = dispensa.dispensa_data_fim
            dia = max(inicio_dispensa, contexto["data_inicio_filtro"])
            ultimo_dia = min(fim_dispensa, contexto["data_fim_filtro"])
            title_periodo = (
                "Dispensa de escala - De "
                f"{inicio_dispensa.strftime('%d/%m/%Y')} até "
                f"{fim_dispensa.strftime('%d/%m/%Y')}"
            )
            while dia <= ultimo_dia:
                if dia in dias_visiveis:
                    if dia not in dados[pessoa]:
                        dados[pessoa].append(dia)
                    # A dispensa tem prioridade sobre qualquer situação diária.
                    periodos_por_dia[pessoa][dia] = {
                        "inicio_ajustado": inicio_dispensa,
                        "fim_ajustado": fim_dispensa,
                        "codigo": "",
                        "tipo": "Dispensa de escala",
                        "tipo_licenca": "Dispensa de escala",
                        "title_periodo": title_periodo,
                        "classe_css": "dispensa-escala",
                        "abreviatura": "",
                        "e_servico": False,
                        "mesmo_dia": inicio_dispensa == fim_dispensa,
                        "prioridade_title": 100,
                    }
                dia += timedelta(days=1)

    tem_filtros_base = bool(escala_selecionada and len(contexto["meses_selecionados"]) <= 2)

    contexto.update({
        "minimo_percentagem": minimo_percentagem,
        "escalas_disponiveis": escalas_disponiveis,
        "escala_selecionada_id": escala_selecionada_id,
        "escala_selecionada": escala_selecionada,
        "escala_foi_filtrada": escala_foi_filtrada,
        "escala_label": escala_label,
        "postos_label": "",
    })

    contexto = construir_contexto_comum_final(
        contexto=contexto,
        dados=dados,
        periodos_por_dia=periodos_por_dia,
        tem_filtros_base=tem_filtros_base,
        total_pessoas=len(dados),
        tipo_vista=tipo_vista,
        titulo_pagina=titulo_pagina,
    )

    return render(request, template_previsao, contexto)


# ============================================================
# View 3: Pesquisa Geral - Serviço Interno
# ============================================================
@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_previsao_efetivo_geral, login_url='/acesso_negado/')
def previsao_efetivo_geral_servico_interno_imprimir(request):
    return previsao_efetivo_geral_servico_imprimir(
        request=request,
        tipo_servico_nome="Serviço Interno",
        tipo_vista="servico_interno",
        titulo_pagina="Previsão do Efetivo - Serviço Interno",
    )


# ============================================================
# View 4: Pesquisa Geral - Serviço Externo
# ============================================================
@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_previsao_efetivo_geral, login_url='/acesso_negado/')
def previsao_efetivo_geral_servico_externo_imprimir(request):
    return previsao_efetivo_geral_servico_imprimir(
        request=request,
        tipo_servico_nome="Serviço Exterior",
        tipo_vista="servico_externo",
        titulo_pagina="Previsão do Efetivo - Serviço Externo",
    )
