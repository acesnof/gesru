from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render
from modulos.gestao.filters import *
from modulos.permissoes import admin_pesquisas_previsao_efetivo_ferias
from django.db.models import Q
from modulos.administracao.models import PostosCategoriasCivisFiltros, CategoriasMilitares
from datetime import date
import calendar
from datetime import timedelta


# ============================================================
# Helper: Postos / Categorias visíveis nos filtros
# ============================================================
def normalizar_texto_postos_filtro(valor):
    """
    Normaliza texto para comparações simples:
    - remove espaços antes/depois;
    - coloca em minúsculas;
    - remove acentuação.

    Isto permite comparar "Praças" com "Pracas" sem problemas.
    """
    import unicodedata

    if valor in [None, ""]:
        return ""

    texto = str(valor).strip().lower()
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(caracter for caracter in texto if not unicodedata.combining(caracter))
    return texto


def obter_key_categoria_militar_postos_filtro(categoria):
    """
    Devolve a key interna do grupo com base no extenso/abreviatura
    do model CategoriasMilitares.

    Só existem estes grupos:
    - oficiais
    - sargentos
    - pracas

    Tudo o que não pertencer a estes 3 grupos será tratado como Civil.
    """
    texto = " ".join([
        normalizar_texto_postos_filtro(getattr(categoria, "extenso", "")),
        normalizar_texto_postos_filtro(getattr(categoria, "abreviatura", "")),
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
    Constrói o filtro dinâmico de Postos / Categorias para as views de férias.

    Regras:
    1. Só aparecem no filtro os postos/categorias escolhidos em PostosCategoriasCivisFiltros.
    2. A abreviatura usada é PostosCategoriasCivis.abreviatura.
    3. A ordenação usada é PostosCategoriasCivis.ordem.
    4. A divisão por Oficiais, Sargentos e Praças vem do model CategoriasMilitares.
    5. Se o posto/categoria não estiver em Oficiais, Sargentos ou Praças, entra em Civis.
    6. Não existe grupo "Outros".
    """

    def parametro_ativo(nome):
        valor = params.get(nome)
        return valor is not None and valor != ""

    grupos_postos_dict = {
        "oficiais": {
            "key": "oficiais",
            "titulo": "Oficiais",
            "classe": "text-danger",
            "postos": [],
        },
        "sargentos": {
            "key": "sargentos",
            "titulo": "Sargentos",
            "classe": "text-navy",
            "postos": [],
        },
        "pracas": {
            "key": "pracas",
            "titulo": "Praças",
            "classe": "text-warning",
            "postos": [],
        },
        "civis": {
            "key": "civis",
            "titulo": "Civis",
            "classe": "text-success",
            "postos": [],
        },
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
        grupo_key = obter_key_categoria_militar_postos_filtro(categoria)

        if grupo_key not in ["oficiais", "sargentos", "pracas"]:
            continue

        for posto_categoria_civil in categoria.postos_categorias_civis.all():
            mapa_posto_para_grupo_militar[posto_categoria_civil.id] = grupo_key

    postos_selecionados = []
    abreviaturas_por_grupo = {
        "oficiais": [],
        "sargentos": [],
        "pracas": [],
        "civis": [],
    }

    for posto in postos_visiveis_filtro:
        abreviatura = (posto.abreviatura or "").strip()

        if not abreviatura:
            continue

        # Regra final pedida:
        # se não for Oficial, Sargento ou Praça, é Civil.
        grupo_key = mapa_posto_para_grupo_militar.get(posto.id, "civis")

        if grupo_key not in ["oficiais", "sargentos", "pracas"]:
            grupo_key = "civis"

        param = f"get_posto_{posto.id}"
        selecionado = parametro_ativo(param)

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

    oficiais_ou = 1 if any(posto in postos_selecionados for posto in oficiais_config) else 0
    oficiais_e = 1 if oficiais_config and all(posto in postos_selecionados for posto in oficiais_config) else 0

    sargentos_ou = 1 if any(posto in postos_selecionados for posto in sargentos_config) else 0
    sargentos_e = 1 if sargentos_config and all(posto in postos_selecionados for posto in sargentos_config) else 0

    pracas_ou = 1 if any(posto in postos_selecionados for posto in pracas_config) else 0
    pracas_e = 1 if pracas_config and all(posto in postos_selecionados for posto in pracas_config) else 0

    civis_ou = 1 if any(posto in postos_selecionados for posto in civis_config) else 0
    civis_e = 1 if civis_config and all(posto in postos_selecionados for posto in civis_config) else 0

    # Variáveis antigas mantidas por compatibilidade com cálculos/templates antigos.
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

    contexto_postos = {
        "grupos_postos": grupos_postos,
        "postos_selecionados": postos_selecionados,

        "oficiais_config": oficiais_config,
        "sargentos_config": sargentos_config,
        "pracas_config": pracas_config,
        "civis_config": civis_config,

        "oficiais_ou": oficiais_ou,
        "oficiais_e": oficiais_e,
        "sargentos_ou": sargentos_ou,
        "sargentos_e": sargentos_e,
        "pracas_ou": pracas_ou,
        "pracas_e": pracas_e,
        "civis_ou": civis_ou,
        "civis_e": civis_e,
    }

    contexto_postos.update(variaveis_antigas)

    return contexto_postos


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_previsao_efetivo_ferias, login_url='/acesso_negado/')
def planeamento_ferias_anual_geral_imprimir(request):
    """
    Planeamento anual de férias - Geral.

    Versão com o mesmo modelo gráfico atual e com periodos_por_dia,
    para permitir que os quadradinhos das células mostrem title:
    De dd/mm/aaaa até dd/mm/aaaa.
    """

    params = request.POST if request.method == "POST" else request.GET
    hoje = date.today()

    def param_ativo(nome):
        valor = params.get(nome)
        return valor is not None and valor != ""

    # ============================================================
    # Percentagens mínimas
    # ============================================================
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

    # ============================================================
    # Férias FND
    # ============================================================
    if param_ativo("get_ferias_fnd"):
        ferias_fnd = 1
        codigos_ferias_fnd = ["FMISS1", "FMISS2"]
    else:
        ferias_fnd = 0
        codigos_ferias_fnd = ["NFMISS1", "NFMISS2"]

    # ============================================================
    # Postos / Categorias
    # ============================================================
    contexto_postos = construir_contexto_postos_categorias_filtro(params)

    grupos_postos = contexto_postos["grupos_postos"]
    postos_selecionados = contexto_postos["postos_selecionados"]

    oficiais_config = contexto_postos["oficiais_config"]
    sargentos_config = contexto_postos["sargentos_config"]
    pracas_config = contexto_postos["pracas_config"]
    civis_config = contexto_postos["civis_config"]

    oficiais_ou = contexto_postos["oficiais_ou"]
    oficiais_e = contexto_postos["oficiais_e"]
    sargentos_ou = contexto_postos["sargentos_ou"]
    sargentos_e = contexto_postos["sargentos_e"]
    pracas_ou = contexto_postos["pracas_ou"]
    pracas_e = contexto_postos["pracas_e"]
    civis_ou = contexto_postos["civis_ou"]
    civis_e = contexto_postos["civis_e"]

    cor = contexto_postos["cor"]
    tcor = contexto_postos["tcor"]
    maj = contexto_postos["maj"]
    cap = contexto_postos["cap"]
    ten = contexto_postos["ten"]
    alf = contexto_postos["alf"]
    aspof = contexto_postos["aspof"]

    smor = contexto_postos["smor"]
    sch = contexto_postos["sch"]
    saj = contexto_postos["saj"]
    prsarg = contexto_postos["prsarg"]
    sesarg = contexto_postos["sesarg"]
    furr = contexto_postos["furr"]
    sefurr = contexto_postos["sefurr"]

    cbmor = contexto_postos["cbmor"]
    cbsec = contexto_postos["cbsec"]
    cbadj = contexto_postos["cbadj"]
    prcb = contexto_postos["prcb"]
    secb = contexto_postos["secb"]
    sold = contexto_postos["sold"]

    asstec = contexto_postos["asstec"]
    assop = contexto_postos["assop"]
    tia = contexto_postos["tia"]

    # ============================================================
    # Subunidades
    # ============================================================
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
        selecionado = param_ativo(param)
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

    # ============================================================
    # Orgânico / Não Orgânico
    # Mantém a lógica original.
    # ============================================================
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

    # ============================================================
    # Ano / meses / dias
    # ============================================================
    ano_atual = hoje.year

    # A pesquisa por anos começa sempre em 2019 e termina 10 anos à frente do ano atual.
    # Exemplo: em 2026 mostra de 2019 até 2036; em 2027 mostra de 2019 até 2037.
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

    meses_selecionados = params.getlist("months")
    meses_selecionados = [str(m).zfill(2) for m in meses_selecionados if str(m).zfill(2) in nomes_meses]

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
        meses_cabecalho.append({
            "numero": mes,
            "nome": nomes_meses[mes].upper(),
            "colspan": max_dia,
        })
        dias.extend([date(ano_selecionado, int(mes), dia) for dia in range(1, max_dia + 1)])

    feriados = list(
        FeriadosGlobal.objects
        .filter(data__year=ano_selecionado)
        .values_list("data", flat=True)
    )

    bissexto = 1 if calendar.isleap(ano_selecionado) else 0
    total_dias_meses = sum(calendar.monthrange(ano_selecionado, int(mes))[1] for mes in meses_selecionados)
    tit_colspan = total_dias_meses + 1

    meses_label = ", ".join([nomes_meses[m] for m in meses_selecionados])
    postos_label = ", ".join(postos_selecionados) if postos_selecionados else "Sem postos selecionados"
    subunidades_label = ", ".join([sub["label"] for sub in subunidades if sub["selecionado"]]) if subunidades_selecionadas else "Sem subunidades selecionadas"

    if organico_sim is False and organico_nao is False:
        organico_label = "Orgânico"
    elif organico_sim is True and organico_nao is True:
        organico_label = "Não Orgânico"
    else:
        organico_label = "Geral"

    # ============================================================
    # Query principal
    # ============================================================
    dados = {}
    periodos_ausencia = {}
    periodos_por_dia = {}
    contrato_fim = {}

    tem_filtros_base = bool(postos_selecionados and subunidades_selecionadas and len(meses_selecionados) <= 3)

    pessoas = User.objects.none()

    if tem_filtros_base:
        pessoas = (
            User.objects
            .filter(
                Q(pessoa_vinculada__conta_administrativa=False) &
                Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
                (
                        Q(pessoa_vinculada_colocacao__cmd_seccmd=organico_sim) |
                        Q(pessoa_vinculada_colocacao__cmd_seccmd=organico_nao)
                ) &
                Q(pessoa_vinculada_colocacao__subunidade__abreviatura__in=subunidades_selecionadas) &
                Q(pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura__in=postos_selecionados) &
                (
                        Q(pessoa_vinculada_identificacao__em_formacao__isnull=True) |
                        Q(pessoa_vinculada_identificacao__em_formacao=False)
                )
            )
            .select_related(
                "pessoa_vinculada",
                "pessoa_vinculada_identificacao",
                "pessoa_vinculada_identificacao__posto_categoria_civil",
                "pessoa_vinculada_identificacao__forma_prestacao_servico",
                "pessoa_vinculada_colocacao",
                "pessoa_vinculada_colocacao__subunidade",
                "pessoa_vinculada_gestao_contratual",
            )
            .order_by("pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
        )

    codigos_ferias = [
                         "FAAM", "ACTM", "FACM", "FTSM",
                         "FAAC", "FACC", "FTSC",
                     ] + codigos_ferias_fnd

    data_inicio_filtro = min(dias) if dias else date(ano_selecionado, 1, 1)
    data_fim_filtro = max(dias) if dias else date(ano_selecionado, 12, 31)

    for pessoa in pessoas:
        dados[pessoa] = []
        periodos_ausencia[pessoa] = []
        periodos_por_dia[pessoa] = {}
        contrato_fim[pessoa.id] = None

        periodos = (
            PessoaVinculadaSituacaoDiariaIndividual.objects
            .filter(
                Q(user=pessoa) &
                Q(data_hora_inicio__date__lte=data_fim_filtro) &
                Q(data_hora_fim__date__gte=data_inicio_filtro) &
                Q(anulado=False) &
                (
                        Q(artigo__codigo_artigo__in=codigos_ferias) |
                        Q(situacao_diaria__tipo="FND")
                )
            )
            .select_related("artigo", "situacao_diaria")
            .order_by("data_hora_inicio", "data_hora_fim")
        )

        for periodo in periodos:
            inicio = periodo.data_hora_inicio.date()
            fim = periodo.data_hora_fim.date()
            fim_title = fim - timedelta(days=1)

            if (
                    periodo.artigo and
                    periodo.artigo.observacoes and
                    "toque de ordem do dia útil anterior" in periodo.artigo.observacoes.lower() and
                    not periodo.continuacao_licenca
            ):
                inicio_title = inicio + timedelta(days=1)
            else:
                inicio_title = inicio

            for dia_titulo in dias:
                if inicio <= dia_titulo <= fim:
                    situacao_nome = ""
                    situacao_tipo = ""

                    if periodo.situacao_diaria:
                        situacao_nome = getattr(periodo.situacao_diaria, "situacao", "") or ""
                        situacao_tipo = getattr(periodo.situacao_diaria, "tipo", "") or ""

                    titulo_situacao = " ".join(
                        str(valor).strip()
                        for valor in [situacao_nome, situacao_tipo]
                        if valor
                    ).strip()

                    if titulo_situacao:
                        titulo_periodo = (
                            f"{titulo_situacao} - "
                            f"De {inicio_title.strftime('%d/%m/%Y')} "
                            f"até {fim_title.strftime('%d/%m/%Y')}"
                        )
                    else:
                        titulo_periodo = (
                            f"De {inicio_title.strftime('%d/%m/%Y')} "
                            f"até {fim_title.strftime('%d/%m/%Y')}"
                        )

                    periodos_por_dia[pessoa][dia_titulo] = {
                        "inicio_ajustado": inicio_title,
                        "fim_ajustado": fim_title,
                        "codigo": periodo.artigo.codigo_artigo if periodo.artigo else "",
                        "situacao": situacao_nome,
                        "tipo": situacao_tipo,
                        "titulo": titulo_periodo,
                    }

            if any(inicio <= dia <= fim for dia in dias):
                periodo_ausencia = {
                    "inicio": inicio,
                    "fim": fim,
                    "artigo": periodo.artigo.codigo_artigo if periodo.artigo else "N/A",
                    "continuacao_licenca": periodo.continuacao_licenca,
                    "dias_uteis_comeca_dia_anterior": periodo.dias_uteis_comeca_dia_anterior,
                    "dias_uteis_comeca_proprio_dia": periodo.dias_uteis_comeca_proprio_dia,
                }
                periodos_ausencia[pessoa].append(periodo_ausencia)

            for dia in dias:
                if (
                        inicio == dia and
                        not (
                                periodo.data_hora_inicio.hour == 14 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 15 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 16 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 17 and periodo.data_hora_inicio.minute == 0
                        )
                ):
                    dados[pessoa].append(dia)
                elif inicio < dia < fim:
                    dados[pessoa].append(dia)

        identificacao = getattr(pessoa, "pessoa_vinculada_identificacao", None)

        if identificacao and identificacao.forma_prestacao_servico:
            forma_servico = identificacao.forma_prestacao_servico.abreviatura

            if forma_servico in ["RV", "RC", "RCE"]:
                gestao_contratual = getattr(pessoa, "pessoa_vinculada_gestao_contratual", None)

                if gestao_contratual:
                    if gestao_contratual.regime_inicial == "RV" and forma_servico == "RV":
                        contrato_fim[pessoa.id] = gestao_contratual.inicio_rv_fim_quinto_contrato
                    elif gestao_contratual.regime_inicial == "RC" and forma_servico == "RC":
                        contrato_fim[pessoa.id] = gestao_contratual.inicio_rc_fim_quinto_contrato

    context = {
        "int_minimo_graduados": int_minimo_graduados,
        "int_minimo_pracas": int_minimo_pracas,
        "minimo_graduados": minimo_graduados,
        "minimo_pracas": minimo_pracas,

        "dados": dados,
        "periodos_ausencia": periodos_ausencia,
        "periodos_por_dia": periodos_por_dia,
        "contrato_fim": contrato_fim,

        "anos": anos,
        "ano_selecionado": ano_selecionado,
        "meses": meses,
        "meses_cabecalho": meses_cabecalho,
        "meses_selecionados": meses_selecionados,
        "nomes_meses": nomes_meses,
        "dias": dias,
        "feriados": feriados,
        "bissexto": bissexto,
        "total_dias_meses": total_dias_meses,
        "tit_colspan": tit_colspan,

        "grupos_postos": grupos_postos,
        "subunidades": subunidades,
        "postos_selecionados": postos_selecionados,
        "subunidades_selecionadas": subunidades_selecionadas,

        "oficiais_ou": oficiais_ou,
        "oficiais_e": oficiais_e,
        "sargentos_ou": sargentos_ou,
        "sargentos_e": sargentos_e,
        "pracas_ou": pracas_ou,
        "pracas_e": pracas_e,
        "civis_ou": civis_ou,
        "civis_e": civis_e,

        "ferias_fnd": ferias_fnd,

        "cor": cor,
        "tcor": tcor,
        "maj": maj,
        "cap": cap,
        "ten": ten,
        "alf": alf,
        "aspof": aspof,
        "smor": smor,
        "sch": sch,
        "saj": saj,
        "prsarg": prsarg,
        "sesarg": sesarg,
        "furr": furr,
        "sefurr": sefurr,
        "cbmor": cbmor,
        "cbsec": cbsec,
        "cbadj": cbadj,
        "prcb": prcb,
        "secb": secb,
        "sold": sold,
        "asstec": asstec,
        "assop": assop,
        "tia": tia,

        "ccs": ccs,
        "compge": compge,
        "ccs_btm": ccs_btm,
        "ctm": ctm,
        "ctmap": ctmap,
        "organico_sim": organico_sim,
        "organico_nao": organico_nao,

        "tem_filtros_base": tem_filtros_base,
        "total_pessoas": len(dados),
        "hoje": hoje,

        "meses_label": meses_label,
        "postos_label": postos_label,
        "subunidades_label": subunidades_label,
        "organico_label": organico_label,
    }

    context.update({
        "tipo_vista": "geral",
        "titulo_pagina": "Planeamento Anual de Férias",
    })

    return render(
        request,
        "gestao/pesquisas/previsao_efetivo/ferias/planeamento_anual_ferias_imprimir.html",
        context,
    )


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_previsao_efetivo_ferias, login_url='/acesso_negado/')
def planeamento_ferias_anual_impedimentos_imprimir(request):
    """
    Planeamento anual de férias por Impedimentos.

    Esta versão usa o mesmo modelo gráfico do Planeamento Geral, mas troca o filtro
    de Subunidades/Orgânico por Impedimentos.
    """

    params = request.POST if request.method == "POST" else request.GET
    hoje = date.today()

    def parametro_ativo(nome):
        valor = params.get(nome)
        return valor is not None and valor != ""

    # ============================================================
    # Percentagens mínimas
    # ============================================================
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

    # ============================================================
    # Férias FND
    # ============================================================
    if parametro_ativo("get_ferias_fnd"):
        ferias_fnd = 1
        codigos_ferias_fnd = ["FMISS1", "FMISS2"]
    else:
        ferias_fnd = 0
        codigos_ferias_fnd = ["NFMISS1", "NFMISS2"]

    # ============================================================
    # Postos / categorias
    # ============================================================
    contexto_postos = construir_contexto_postos_categorias_filtro(params)

    grupos_postos = contexto_postos["grupos_postos"]
    postos_selecionados = contexto_postos["postos_selecionados"]

    oficiais_config = contexto_postos["oficiais_config"]
    sargentos_config = contexto_postos["sargentos_config"]
    pracas_config = contexto_postos["pracas_config"]
    civis_config = contexto_postos["civis_config"]

    oficiais_ou = contexto_postos["oficiais_ou"]
    oficiais_e = contexto_postos["oficiais_e"]
    sargentos_ou = contexto_postos["sargentos_ou"]
    sargentos_e = contexto_postos["sargentos_e"]
    pracas_ou = contexto_postos["pracas_ou"]
    pracas_e = contexto_postos["pracas_e"]
    civis_ou = contexto_postos["civis_ou"]
    civis_e = contexto_postos["civis_e"]

    cor = contexto_postos["cor"]
    tcor = contexto_postos["tcor"]
    maj = contexto_postos["maj"]
    cap = contexto_postos["cap"]
    ten = contexto_postos["ten"]
    alf = contexto_postos["alf"]
    aspof = contexto_postos["aspof"]

    smor = contexto_postos["smor"]
    sch = contexto_postos["sch"]
    saj = contexto_postos["saj"]
    prsarg = contexto_postos["prsarg"]
    sesarg = contexto_postos["sesarg"]
    furr = contexto_postos["furr"]
    sefurr = contexto_postos["sefurr"]

    cbmor = contexto_postos["cbmor"]
    cbsec = contexto_postos["cbsec"]
    cbadj = contexto_postos["cbadj"]
    prcb = contexto_postos["prcb"]
    secb = contexto_postos["secb"]
    sold = contexto_postos["sold"]

    asstec = contexto_postos["asstec"]
    assop = contexto_postos["assop"]
    tia = contexto_postos["tia"]

    # ============================================================
    # Impedimentos
    # ============================================================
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
        selecionado = parametro_ativo(item["param"])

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

    secpes = "SecPes" if "SecPes" in impedimentos_dependencia_selecionados else "NSecPes"
    sois = "SOIS" if "SOIS" in impedimentos_dependencia_selecionados else "NSOIS"
    seclog = "SecLog" if "SecLog" in impedimentos_dependencia_selecionados else "NSecLog"
    secform = "SecForm" if "SecForm" in impedimentos_dependencia_selecionados else "NSecForm"
    secrcmd = "Secretaria de Comando" if "Secretaria de Comando" in impedimentos_funcao_selecionados else "NSecretaria de Comando"
    subsecfin = "SubSecção Financeira" if "SubSecção Financeira" in impedimentos_funcao_selecionados else "NSubSecção Financeira"
    scsi = "Secção Informática - SCSI" if "Secção Informática - SCSI" in impedimentos_funcao_selecionados else "NSecção Informática - SCSI"
    unisaude = "Unidade de Saúde" if "Unidade de Saúde" in impedimentos_funcao_selecionados else "NUnidade de Saúde"
    secalim = "Secção de Alimentação" if "Secção de Alimentação" in impedimentos_funcao_selecionados else "NSecção de Alimentação"
    secobras = "Secção de Conservação e Obras" if "Secção de Conservação e Obras" in impedimentos_funcao_selecionados else "NSecção de Conservação e Obras"
    ofauto = "Oficinas Auto" if "Oficinas Auto" in impedimentos_funcao_selecionados else "NOficinas Auto"
    pqautoun = "Parque Auto Un" if "Parque Auto Un" in impedimentos_funcao_selecionados else "NParque Auto Un"

    # ============================================================
    # Ano / meses / dias
    # ============================================================
    ano_atual = hoje.year

    # A pesquisa por anos começa sempre em 2019 e termina 10 anos à frente do ano atual.
    # Exemplo: em 2026 mostra de 2019 até 2036; em 2027 mostra de 2019 até 2037.
    ano_inicio_pesquisa = 2019
    ano_fim_pesquisa = ano_atual + 10
    anos = list(range(ano_inicio_pesquisa, ano_fim_pesquisa + 1))

    try:
        ano_selecionado = int(params.get("year", ano_atual))
    except (TypeError, ValueError):
        ano_selecionado = ano_atual

    if ano_selecionado < ano_inicio_pesquisa or ano_selecionado > ano_fim_pesquisa:
        ano_selecionado = ano_atual

    meses_selecionados = params.getlist("months")
    meses_selecionados = [str(m).zfill(2) for m in meses_selecionados if str(m).zfill(2) in [f"{i:02d}" for i in range(1, 13)]]

    if not meses_selecionados:
        meses_selecionados = ["01"]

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
        meses_cabecalho.append({
            "numero": mes,
            "nome": nomes_meses[mes],
            "colspan": max_dia,
        })
        dias.extend([date(ano_selecionado, int(mes), dia) for dia in range(1, max_dia + 1)])

    feriados = FeriadosGlobal.objects.filter(data__year=ano_selecionado).values_list("data", flat=True)
    bissexto = 1 if calendar.isleap(ano_selecionado) else 0

    total_dias_meses = sum(calendar.monthrange(ano_selecionado, int(mes))[1] for mes in meses_selecionados)
    tit_colspan = total_dias_meses + 1

    # ============================================================
    # Labels do cabeçalho
    # ============================================================
    meses_label = ", ".join([nomes_meses[mes] for mes in meses_selecionados])

    postos_label_partes = []
    for grupo in grupos_postos:
        selecionados_grupo = [p["abreviatura"] for p in grupo["postos"] if p["selecionado"]]
        if len(selecionados_grupo) == len(grupo["postos"]):
            postos_label_partes.append(grupo["titulo"])
        elif selecionados_grupo:
            postos_label_partes.extend(selecionados_grupo)

    postos_label = ", ".join(postos_label_partes) if postos_label_partes else "Sem postos/categorias selecionados"
    impedimentos_label = ", ".join(impedimentos_labels_selecionados) if impedimentos_labels_selecionados else "Sem impedimentos selecionados"

    tem_filtros_base = bool(
        postos_selecionados and
        (impedimentos_dependencia_selecionados or impedimentos_funcao_selecionados) and
        len(meses_selecionados) <= 3
    )

    # ============================================================
    # Query de pessoas
    # ============================================================
    dados = {}
    periodos_ausencia = {}
    contrato_fim = {}
    periodos_por_dia = {}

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
                (
                        Q(pessoa_vinculada_identificacao__em_formacao__isnull=True) |
                        Q(pessoa_vinculada_identificacao__em_formacao=False)
                )
            )
            .select_related(
                "pessoa_vinculada",
                "pessoa_vinculada_identificacao",
                "pessoa_vinculada_identificacao__posto_categoria_civil",
                "pessoa_vinculada_identificacao__forma_prestacao_servico",
                "pessoa_vinculada_colocacao",
                "pessoa_vinculada_colocacao__subunidade",
                "pessoa_vinculada_gestao_contratual",
            )
            .distinct()
            .order_by("pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
        )

    for pessoa in pessoas:
        dados[pessoa] = []
        periodos_ausencia[pessoa] = []
        periodos_por_dia[pessoa] = {}
        contrato_fim[pessoa.id] = None

        periodos = (
            PessoaVinculadaSituacaoDiariaIndividual.objects
            .filter(
                Q(user=pessoa) &
                Q(data_hora_inicio__year__lte=ano_selecionado) &
                Q(data_hora_fim__year__gte=ano_selecionado) &
                Q(anulado=False) &
                (
                        Q(artigo__codigo_artigo="FAAM") |
                        Q(artigo__codigo_artigo="ACTM") |
                        Q(artigo__codigo_artigo="FACM") |
                        Q(artigo__codigo_artigo="FTSM") |
                        Q(artigo__codigo_artigo="FAAC") |
                        Q(artigo__codigo_artigo="FACC") |
                        Q(artigo__codigo_artigo="FTSC") |
                        Q(artigo__codigo_artigo__in=codigos_ferias_fnd) |
                        Q(situacao_diaria__tipo="FND")
                )
            )
            .exclude(
                Q(data_hora_inicio__year__lt=ano_selecionado, data_hora_fim__year__lt=ano_selecionado) |
                Q(data_hora_inicio__year__gt=ano_selecionado, data_hora_fim__year__gt=ano_selecionado)
            )
            .select_related("artigo", "situacao_diaria")
            .order_by("data_hora_inicio")
        )

        for periodo in periodos:
            inicio = periodo.data_hora_inicio.date()
            fim = periodo.data_hora_fim.date()
            fim_title = fim - timedelta(days=1)

            if (
                    periodo.artigo and
                    periodo.artigo.observacoes and
                    "toque de ordem do dia útil anterior" in periodo.artigo.observacoes.lower() and
                    not periodo.continuacao_licenca
            ):
                inicio_title = inicio + timedelta(days=1)
            else:
                inicio_title = inicio

            for dia_titulo in dias:
                if inicio <= dia_titulo <= fim:
                    situacao_nome = ""
                    situacao_tipo = ""

                    if periodo.situacao_diaria:
                        situacao_nome = getattr(periodo.situacao_diaria, "situacao", "") or ""
                        situacao_tipo = getattr(periodo.situacao_diaria, "tipo", "") or ""

                    titulo_situacao = " ".join(
                        str(valor).strip()
                        for valor in [situacao_nome, situacao_tipo]
                        if valor
                    ).strip()

                    if titulo_situacao:
                        titulo_periodo = (
                            f"{titulo_situacao} - "
                            f"De {inicio_title.strftime('%d/%m/%Y')} "
                            f"até {fim_title.strftime('%d/%m/%Y')}"
                        )
                    else:
                        titulo_periodo = (
                            f"De {inicio_title.strftime('%d/%m/%Y')} "
                            f"até {fim_title.strftime('%d/%m/%Y')}"
                        )

                    periodos_por_dia[pessoa][dia_titulo] = {
                        "inicio_ajustado": inicio_title,
                        "fim_ajustado": fim_title,
                        "codigo": periodo.artigo.codigo_artigo if periodo.artigo else "",
                        "situacao": situacao_nome,
                        "tipo": situacao_tipo,
                        "titulo": titulo_periodo,
                    }

            if any(inicio <= dia <= fim for dia in dias):
                periodo_ausencia = {
                    "inicio": inicio,
                    "fim": fim,
                    "artigo": periodo.artigo.codigo_artigo if periodo.artigo else "N/A",
                    "continuacao_licenca": periodo.continuacao_licenca,
                    "dias_uteis_comeca_dia_anterior": periodo.dias_uteis_comeca_dia_anterior,
                    "dias_uteis_comeca_proprio_dia": periodo.dias_uteis_comeca_proprio_dia,
                }
                periodos_ausencia[pessoa].append(periodo_ausencia)

            for dia in dias:
                if (
                        inicio == dia and
                        not (
                                periodo.data_hora_inicio.hour == 14 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 15 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 16 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 17 and periodo.data_hora_inicio.minute == 0
                        )
                ):
                    dados[pessoa].append(dia)
                elif inicio < dia < fim:
                    dados[pessoa].append(dia)

        if hasattr(pessoa, "pessoa_vinculada_identificacao") and pessoa.pessoa_vinculada_identificacao.forma_prestacao_servico:
            forma_servico = pessoa.pessoa_vinculada_identificacao.forma_prestacao_servico.abreviatura

            if forma_servico in ["RV", "RC", "RCE"] and hasattr(pessoa, "pessoa_vinculada_gestao_contratual"):
                gestao_contratual = pessoa.pessoa_vinculada_gestao_contratual

                if gestao_contratual.regime_inicial == "RV" and forma_servico == "RV":
                    contrato_fim[pessoa.id] = gestao_contratual.inicio_rv_fim_quinto_contrato
                elif gestao_contratual.regime_inicial == "RC" and forma_servico == "RC":
                    contrato_fim[pessoa.id] = gestao_contratual.inicio_rc_fim_quinto_contrato

    context = {
        "hoje": hoje,
        "dados": dados,
        "periodos_ausencia": periodos_ausencia,
        "periodos_por_dia": periodos_por_dia,
        "contrato_fim": contrato_fim,
        "total_pessoas": pessoas.count() if tem_filtros_base else 0,
        "tem_filtros_base": tem_filtros_base,

        "anos": anos,
        "ano_selecionado": ano_selecionado,
        "meses": meses,
        "meses_cabecalho": meses_cabecalho,
        "meses_selecionados": meses_selecionados,
        "nomes_meses": nomes_meses,
        "dias": dias,
        "feriados": feriados,
        "bissexto": bissexto,
        "total_dias_meses": total_dias_meses,
        "tit_colspan": tit_colspan,

        "meses_label": meses_label,
        "postos_label": postos_label,
        "impedimentos_label": impedimentos_label,

        "grupos_postos": grupos_postos,
        "impedimentos": impedimentos,

        "oficiais_ou": oficiais_ou,
        "oficiais_e": oficiais_e,
        "sargentos_ou": sargentos_ou,
        "sargentos_e": sargentos_e,
        "pracas_ou": pracas_ou,
        "pracas_e": pracas_e,
        "civis_ou": civis_ou,
        "civis_e": civis_e,

        "ferias_fnd": ferias_fnd,

        "cor": cor,
        "tcor": tcor,
        "maj": maj,
        "cap": cap,
        "ten": ten,
        "alf": alf,
        "aspof": aspof,
        "smor": smor,
        "sch": sch,
        "saj": saj,
        "prsarg": prsarg,
        "sesarg": sesarg,
        "furr": furr,
        "sefurr": sefurr,
        "cbmor": cbmor,
        "cbsec": cbsec,
        "cbadj": cbadj,
        "prcb": prcb,
        "secb": secb,
        "sold": sold,
        "asstec": asstec,
        "assop": assop,
        "tia": tia,

        "secpes": secpes,
        "sois": sois,
        "seclog": seclog,
        "secform": secform,
        "secrcmd": secrcmd,
        "subsecfin": subsecfin,
        "scsi": scsi,
        "unisaude": unisaude,
        "secalim": secalim,
        "secobras": secobras,
        "ofauto": ofauto,
        "pqautoun": pqautoun,

        "minimo_graduados": minimo_graduados,
        "minimo_pracas": minimo_pracas,
        "int_minimo_graduados": int_minimo_graduados,
        "int_minimo_pracas": int_minimo_pracas,
    }

    context.update({
        "tipo_vista": "impedimentos",
        "titulo_pagina": "Planeamento Anual de Férias - Impedimentos",
    })

    return render(
        request,
        "gestao/pesquisas/previsao_efetivo/ferias/planeamento_anual_ferias_imprimir.html",
        context,
    )


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_previsao_efetivo_ferias, login_url='/acesso_negado/')
def planeamento_ferias_anual_servico_interno_imprimir(request):
    """
    Planeamento anual de férias por Escala de Serviço Interno.

    Esta versão usa o mesmo modelo gráfico do Planeamento Geral, mas troca os filtros
    de Postos/Subunidades/Impedimentos por uma seleção única de Escala de Serviço.
    A seleção da escala é feita por radio button, porque só pode existir uma escala
    escolhida de cada vez.
    """

    params = request.POST if request.method == "POST" else request.GET
    hoje = date.today()

    def parametro_ativo(nome):
        valor = params.get(nome)
        return valor is not None and valor != ""

    # ============================================================
    # Percentagens mínimas
    # ============================================================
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

    # ============================================================
    # Férias FND / Dispensas de Escala
    # ============================================================
    if parametro_ativo("get_ferias_fnd"):
        ferias_fnd = 1
        codigos_ferias_fnd = ["FMISS1", "FMISS2"]
    else:
        ferias_fnd = 0
        codigos_ferias_fnd = ["NFMISS1", "NFMISS2"]

    dispensa_escala = 1 if parametro_ativo("get_dispensa_escala") else 0

    # ============================================================
    # Ano / meses / dias
    # ============================================================
    ano_atual = hoje.year

    # A pesquisa por anos começa sempre em 2019 e termina 10 anos à frente do ano atual.
    # Exemplo: em 2026 mostra de 2019 até 2036; em 2027 mostra de 2019 até 2037.
    ano_inicio_pesquisa = 2019
    ano_fim_pesquisa = ano_atual + 10
    anos = list(range(ano_inicio_pesquisa, ano_fim_pesquisa + 1))

    try:
        ano_selecionado = int(params.get("year", ano_atual))
    except (TypeError, ValueError):
        ano_selecionado = ano_atual

    if ano_selecionado < ano_inicio_pesquisa or ano_selecionado > ano_fim_pesquisa:
        ano_selecionado = ano_atual

    meses_validos = [f"{i:02d}" for i in range(1, 13)]
    meses_selecionados = params.getlist("months")
    meses_selecionados = [str(m).zfill(2) for m in meses_selecionados if str(m).zfill(2) in meses_validos]

    if not meses_selecionados:
        meses_selecionados = ["01"]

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

    feriados = FeriadosGlobal.objects.filter(data__year=ano_selecionado).values_list("data", flat=True)

    if (ano_selecionado % 4 == 0 and ano_selecionado % 100 != 0) or (ano_selecionado % 400 == 0):
        bissexto = 1
    else:
        bissexto = 0

    total_dias_meses = sum(calendar.monthrange(ano_selecionado, int(mes))[1] for mes in meses_selecionados)
    tit_colspan = total_dias_meses + 1

    meses_label = ", ".join([nomes_meses.get(mes, mes) for mes in meses_selecionados])

    # ============================================================
    # Escalas de Serviço Interno
    # ============================================================
    escalas_disponiveis = (
        EscalasServico.objects
        .filter(ativa=True, tipo_servico__nome="Serviço Interno")
        .order_by("nome")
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

    # A percentagem mínima é escolhida pela natureza provável da escala.
    # Escalas com designação claramente ligada a Praças usam o mínimo das Praças;
    # as restantes usam o mínimo dos Graduados.
    escala_nome_normalizado = escala_label.lower()
    if any(palavra in escala_nome_normalizado for palavra in ["praça", "praças", "cabo", "cabos", "sold", "soldado"]):
        minimo_percentagem = int_minimo_pracas
    else:
        minimo_percentagem = int_minimo_graduados

    # ============================================================
    # Pessoas da escala selecionada
    # ============================================================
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
                "pessoa_vinculada__user__pessoa_vinculada_identificacao__forma_prestacao_servico",
                "pessoa_vinculada__user__pessoa_vinculada_colocacao",
                "pessoa_vinculada__user__pessoa_vinculada_colocacao__subunidade",
                "pessoa_vinculada__user__pessoa_vinculada_gestao_contratual",
            )
        )

        for vinculo in vinculacoes:
            if vinculo.pessoa_vinculada and hasattr(vinculo.pessoa_vinculada, "user") and vinculo.pessoa_vinculada.user:
                pessoas.append(vinculo.pessoa_vinculada.user)

        pessoas = sorted(
            pessoas,
            key=lambda u: getattr(
                getattr(u, "pessoa_vinculada_identificacao", None),
                "codigo_antiguidade_relativa",
                999999,
            ) or 999999,
        )

    # ============================================================
    # Dados de ausências, períodos e contratos
    # ============================================================
    dados = {}
    periodos_ausencia = {}
    contrato_fim = {}
    periodos_por_dia = {}

    codigos_ferias = [
                         "FAAM", "ACTM", "FACM", "FTSM",
                         "FAAC", "FACC", "FTSC",
                     ] + codigos_ferias_fnd

    data_inicio_filtro = min(dias) if dias else date(ano_selecionado, 1, 1)
    data_fim_filtro = max(dias) if dias else date(ano_selecionado, 12, 31)

    for pessoa in pessoas:
        dados[pessoa] = []
        periodos_ausencia[pessoa] = []
        periodos_por_dia[pessoa] = {}

        periodos = (
            PessoaVinculadaSituacaoDiariaIndividual.objects
            .filter(
                Q(user=pessoa) &
                Q(data_hora_inicio__date__lte=data_fim_filtro) &
                Q(data_hora_fim__date__gte=data_inicio_filtro) &
                Q(anulado=False) &
                (
                        Q(artigo__codigo_artigo__in=codigos_ferias) |
                        Q(situacao_diaria__tipo="FND")
                )
            )
            .select_related("artigo", "situacao_diaria")
            .order_by("data_hora_inicio", "data_hora_fim")
        )

        for periodo in periodos:
            inicio_periodo = periodo.data_hora_inicio.date()
            fim_periodo = periodo.data_hora_fim.date()

            if inicio_periodo <= data_fim_filtro and fim_periodo >= data_inicio_filtro:
                periodo_ausencia = {
                    "inicio": inicio_periodo,
                    "fim": fim_periodo,
                    "artigo": periodo.artigo.codigo_artigo if periodo.artigo else "N/A",
                    "continuacao_licenca": periodo.continuacao_licenca,
                    "dias_uteis_comeca_dia_anterior": periodo.dias_uteis_comeca_dia_anterior,
                    "dias_uteis_comeca_proprio_dia": periodo.dias_uteis_comeca_proprio_dia,
                    "dias_corridos_comeca_proprio_dia": periodo.dias_corridos_comeca_proprio_dia,
                }
                periodos_ausencia[pessoa].append(periodo_ausencia)

            for dia in dias:
                if (
                        inicio_periodo == dia and
                        not (
                                periodo.data_hora_inicio.hour == 14 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 15 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 16 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 17 and periodo.data_hora_inicio.minute == 0
                        )
                ):
                    dados[pessoa].append(dia)
                elif inicio_periodo < dia < fim_periodo:
                    dados[pessoa].append(dia)

        # Informação por dia para o title das células
        periodos_titulo = (
            PessoaVinculadaSituacaoDiariaIndividual.objects
            .filter(
                user=pessoa,
                data_hora_inicio__date__lte=data_fim_filtro,
                data_hora_fim__date__gte=data_inicio_filtro,
                anulado=False,
            )
            .select_related("artigo", "situacao_diaria")
        )

        for periodo in periodos_titulo:
            inicio = periodo.data_hora_inicio.date()
            fim_real = periodo.data_hora_fim.date()
            fim_title = fim_real - timedelta(days=1)

            if (
                    periodo.artigo and
                    periodo.artigo.observacoes and
                    "toque de ordem do dia útil anterior" in periodo.artigo.observacoes.lower() and
                    not periodo.continuacao_licenca
            ):
                inicio_title = inicio + timedelta(days=1)
            else:
                inicio_title = inicio

            for dia in dias:
                if inicio <= dia <= fim_real:
                    situacao_nome = ""
                    situacao_tipo = ""

                    if periodo.situacao_diaria:
                        situacao_nome = getattr(periodo.situacao_diaria, "situacao", "") or ""
                        situacao_tipo = getattr(periodo.situacao_diaria, "tipo", "") or ""

                    titulo_situacao = " ".join(
                        str(valor).strip()
                        for valor in [situacao_nome, situacao_tipo]
                        if valor
                    ).strip()

                    if titulo_situacao:
                        titulo_periodo = (
                            f"{titulo_situacao} - "
                            f"De {inicio_title.strftime('%d/%m/%Y')} "
                            f"até {fim_title.strftime('%d/%m/%Y')}"
                        )
                    else:
                        titulo_periodo = (
                            f"De {inicio_title.strftime('%d/%m/%Y')} "
                            f"até {fim_title.strftime('%d/%m/%Y')}"
                        )

                    periodos_por_dia[pessoa][dia] = {
                        "inicio_ajustado": inicio_title,
                        "fim_ajustado": fim_title,
                        "codigo": periodo.artigo.codigo_artigo if periodo.artigo else "",
                        "situacao": situacao_nome,
                        "tipo": situacao_tipo,
                        "titulo": titulo_periodo,
                    }

        contrato_fim[pessoa.id] = None

        if hasattr(pessoa, "pessoa_vinculada_identificacao") and pessoa.pessoa_vinculada_identificacao.forma_prestacao_servico:
            forma_servico = pessoa.pessoa_vinculada_identificacao.forma_prestacao_servico.abreviatura

            if forma_servico in ["RV", "RC", "RCE"] and hasattr(pessoa, "pessoa_vinculada_gestao_contratual"):
                gestao_contratual = pessoa.pessoa_vinculada_gestao_contratual

                if gestao_contratual.regime_inicial == "RV" and forma_servico == "RV":
                    contrato_fim[pessoa.id] = gestao_contratual.inicio_rv_fim_quinto_contrato
                elif gestao_contratual.regime_inicial == "RC" and forma_servico == "RC":
                    contrato_fim[pessoa.id] = gestao_contratual.inicio_rc_fim_quinto_contrato

    # ============================================================
    # Dispensas de escala
    # ============================================================
    dispensas = {}

    if escala_selecionada and dias:
        for vinculo in vinculacoes:
            user = vinculo.pessoa_vinculada.user if vinculo.pessoa_vinculada else None
            if not user:
                continue

            dispensas_qs = PessoaVinculadaEscalasServicoDispensas.objects.filter(
                escalamento=vinculo,
                dispensa_data_inicio__lte=data_fim_filtro,
                dispensa_data_fim__gte=data_inicio_filtro,
            )

            for dispensa in dispensas_qs:
                total_dias_dispensa = (dispensa.dispensa_data_fim - dispensa.dispensa_data_inicio).days + 1

                for offset in range(total_dias_dispensa):
                    dia = dispensa.dispensa_data_inicio + timedelta(days=offset)

                    if dia not in dias:
                        continue

                    if user not in dispensas:
                        dispensas[user] = {}

                    dispensas[user][dia] = {
                        "inicio": dispensa.dispensa_data_inicio,
                        "fim": dispensa.dispensa_data_fim,
                    }

    # ============================================================
    # Contexto
    # ============================================================
    tem_filtros_base = bool(escala_selecionada and len(meses_selecionados) <= 3)
    total_pessoas = len(pessoas)

    context = {
        "hoje": hoje,

        "int_minimo_graduados": int_minimo_graduados,
        "int_minimo_pracas": int_minimo_pracas,
        "minimo_graduados": minimo_graduados,
        "minimo_pracas": minimo_pracas,
        "minimo_percentagem": minimo_percentagem,

        "dados": dados,
        "periodos_ausencia": periodos_ausencia,
        "periodos_por_dia": periodos_por_dia,
        "contrato_fim": contrato_fim,
        "dispensas": dispensas,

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

        "ferias_fnd": ferias_fnd,
        "dispensa_escala": dispensa_escala,

        "escalas_disponiveis": escalas_disponiveis,
        "escala_selecionada_id": escala_selecionada_id,
        "escala_selecionada": escala_selecionada,
        "escala_foi_filtrada": escala_foi_filtrada,
        "escala_label": escala_label,

        "tem_filtros_base": tem_filtros_base,
        "total_pessoas": total_pessoas,
    }

    context.update({
        "tipo_vista": "servico_interno",
        "titulo_pagina": "Planeamento Anual de Férias - Serviço Interno",
    })

    return render(
        request,
        "gestao/pesquisas/previsao_efetivo/ferias/planeamento_anual_ferias_imprimir.html",
        context,
    )


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_previsao_efetivo_ferias, login_url='/acesso_negado/')
def planeamento_ferias_anual_servico_externo_imprimir(request):
    """
    Planeamento anual de férias por Escala de Serviço Externo.

    Esta versão usa o mesmo modelo gráfico do Planeamento Geral, mas troca os filtros
    de Postos/Subunidades/Impedimentos por uma seleção única de Escala de Serviço.
    A seleção da escala é feita por radio button, porque só pode existir uma escala
    escolhida de cada vez.
    """

    params = request.POST if request.method == "POST" else request.GET
    hoje = date.today()

    def parametro_ativo(nome):
        valor = params.get(nome)
        return valor is not None and valor != ""

    # ============================================================
    # Percentagens mínimas
    # ============================================================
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

    # ============================================================
    # Férias FND / Dispensas de Escala
    # ============================================================
    if parametro_ativo("get_ferias_fnd"):
        ferias_fnd = 1
        codigos_ferias_fnd = ["FMISS1", "FMISS2"]
    else:
        ferias_fnd = 0
        codigos_ferias_fnd = ["NFMISS1", "NFMISS2"]

    dispensa_escala = 1 if parametro_ativo("get_dispensa_escala") else 0

    # ============================================================
    # Ano / meses / dias
    # ============================================================
    ano_atual = hoje.year

    # A pesquisa por anos começa sempre em 2019 e termina 10 anos à frente do ano atual.
    # Exemplo: em 2026 mostra de 2019 até 2036; em 2027 mostra de 2019 até 2037.
    ano_inicio_pesquisa = 2019
    ano_fim_pesquisa = ano_atual + 10
    anos = list(range(ano_inicio_pesquisa, ano_fim_pesquisa + 1))

    try:
        ano_selecionado = int(params.get("year", ano_atual))
    except (TypeError, ValueError):
        ano_selecionado = ano_atual

    if ano_selecionado < ano_inicio_pesquisa or ano_selecionado > ano_fim_pesquisa:
        ano_selecionado = ano_atual

    meses_validos = [f"{i:02d}" for i in range(1, 13)]
    meses_selecionados = params.getlist("months")
    meses_selecionados = [str(m).zfill(2) for m in meses_selecionados if str(m).zfill(2) in meses_validos]

    if not meses_selecionados:
        meses_selecionados = ["01"]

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

    feriados = FeriadosGlobal.objects.filter(data__year=ano_selecionado).values_list("data", flat=True)

    if (ano_selecionado % 4 == 0 and ano_selecionado % 100 != 0) or (ano_selecionado % 400 == 0):
        bissexto = 1
    else:
        bissexto = 0

    total_dias_meses = sum(calendar.monthrange(ano_selecionado, int(mes))[1] for mes in meses_selecionados)
    tit_colspan = total_dias_meses + 1

    meses_label = ", ".join([nomes_meses.get(mes, mes) for mes in meses_selecionados])

    # ============================================================
    # Escalas de Serviço Externo
    # ============================================================
    escalas_disponiveis = (
        EscalasServico.objects
        .filter(ativa=True, tipo_servico__nome="Serviço Exterior")
        .order_by("nome")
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

    # A percentagem mínima é escolhida pela natureza provável da escala.
    # Escalas com designação claramente ligada a Praças usam o mínimo das Praças;
    # as restantes usam o mínimo dos Graduados.
    escala_nome_normalizado = escala_label.lower()
    if any(palavra in escala_nome_normalizado for palavra in ["praça", "praças", "cabo", "cabos", "sold", "soldado"]):
        minimo_percentagem = int_minimo_pracas
    else:
        minimo_percentagem = int_minimo_graduados

    # ============================================================
    # Pessoas da escala selecionada
    # ============================================================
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
                "pessoa_vinculada__user__pessoa_vinculada_identificacao__forma_prestacao_servico",
                "pessoa_vinculada__user__pessoa_vinculada_colocacao",
                "pessoa_vinculada__user__pessoa_vinculada_colocacao__subunidade",
                "pessoa_vinculada__user__pessoa_vinculada_gestao_contratual",
            )
        )

        for vinculo in vinculacoes:
            if vinculo.pessoa_vinculada and hasattr(vinculo.pessoa_vinculada, "user") and vinculo.pessoa_vinculada.user:
                pessoas.append(vinculo.pessoa_vinculada.user)

        pessoas = sorted(
            pessoas,
            key=lambda u: getattr(
                getattr(u, "pessoa_vinculada_identificacao", None),
                "codigo_antiguidade_relativa",
                999999,
            ) or 999999,
        )

    # ============================================================
    # Dados de ausências, períodos e contratos
    # ============================================================
    dados = {}
    periodos_ausencia = {}
    contrato_fim = {}
    periodos_por_dia = {}

    codigos_ferias = [
                         "FAAM", "ACTM", "FACM", "FTSM",
                         "FAAC", "FACC", "FTSC",
                     ] + codigos_ferias_fnd

    data_inicio_filtro = min(dias) if dias else date(ano_selecionado, 1, 1)
    data_fim_filtro = max(dias) if dias else date(ano_selecionado, 12, 31)

    for pessoa in pessoas:
        dados[pessoa] = []
        periodos_ausencia[pessoa] = []
        periodos_por_dia[pessoa] = {}

        periodos = (
            PessoaVinculadaSituacaoDiariaIndividual.objects
            .filter(
                Q(user=pessoa) &
                Q(data_hora_inicio__date__lte=data_fim_filtro) &
                Q(data_hora_fim__date__gte=data_inicio_filtro) &
                Q(anulado=False) &
                (
                        Q(artigo__codigo_artigo__in=codigos_ferias) |
                        Q(situacao_diaria__tipo="FND")
                )
            )
            .select_related("artigo", "situacao_diaria")
            .order_by("data_hora_inicio", "data_hora_fim")
        )

        for periodo in periodos:
            inicio_periodo = periodo.data_hora_inicio.date()
            fim_periodo = periodo.data_hora_fim.date()

            if inicio_periodo <= data_fim_filtro and fim_periodo >= data_inicio_filtro:
                periodo_ausencia = {
                    "inicio": inicio_periodo,
                    "fim": fim_periodo,
                    "artigo": periodo.artigo.codigo_artigo if periodo.artigo else "N/A",
                    "continuacao_licenca": periodo.continuacao_licenca,
                    "dias_uteis_comeca_dia_anterior": periodo.dias_uteis_comeca_dia_anterior,
                    "dias_uteis_comeca_proprio_dia": periodo.dias_uteis_comeca_proprio_dia,
                    "dias_corridos_comeca_proprio_dia": periodo.dias_corridos_comeca_proprio_dia,
                }
                periodos_ausencia[pessoa].append(periodo_ausencia)

            for dia in dias:
                if (
                        inicio_periodo == dia and
                        not (
                                periodo.data_hora_inicio.hour == 14 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 15 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 16 and periodo.data_hora_inicio.minute in [0, 30] or
                                periodo.data_hora_inicio.hour == 17 and periodo.data_hora_inicio.minute == 0
                        )
                ):
                    dados[pessoa].append(dia)
                elif inicio_periodo < dia < fim_periodo:
                    dados[pessoa].append(dia)

        # Informação por dia para o title das células
        periodos_titulo = (
            PessoaVinculadaSituacaoDiariaIndividual.objects
            .filter(
                user=pessoa,
                data_hora_inicio__date__lte=data_fim_filtro,
                data_hora_fim__date__gte=data_inicio_filtro,
                anulado=False,
            )
            .select_related("artigo", "situacao_diaria")
        )

        for periodo in periodos_titulo:
            inicio = periodo.data_hora_inicio.date()
            fim_real = periodo.data_hora_fim.date()
            fim_title = fim_real - timedelta(days=1)

            if (
                    periodo.artigo and
                    periodo.artigo.observacoes and
                    "toque de ordem do dia útil anterior" in periodo.artigo.observacoes.lower() and
                    not periodo.continuacao_licenca
            ):
                inicio_title = inicio + timedelta(days=1)
            else:
                inicio_title = inicio

            for dia in dias:
                if inicio <= dia <= fim_real:
                    situacao_nome = ""
                    situacao_tipo = ""

                    if periodo.situacao_diaria:
                        situacao_nome = getattr(periodo.situacao_diaria, "situacao", "") or ""
                        situacao_tipo = getattr(periodo.situacao_diaria, "tipo", "") or ""

                    titulo_situacao = " ".join(
                        str(valor).strip()
                        for valor in [situacao_nome, situacao_tipo]
                        if valor
                    ).strip()

                    if titulo_situacao:
                        titulo_periodo = (
                            f"{titulo_situacao} - "
                            f"De {inicio_title.strftime('%d/%m/%Y')} "
                            f"até {fim_title.strftime('%d/%m/%Y')}"
                        )
                    else:
                        titulo_periodo = (
                            f"De {inicio_title.strftime('%d/%m/%Y')} "
                            f"até {fim_title.strftime('%d/%m/%Y')}"
                        )

                    periodos_por_dia[pessoa][dia] = {
                        "inicio_ajustado": inicio_title,
                        "fim_ajustado": fim_title,
                        "codigo": periodo.artigo.codigo_artigo if periodo.artigo else "",
                        "situacao": situacao_nome,
                        "tipo": situacao_tipo,
                        "titulo": titulo_periodo,
                    }

        contrato_fim[pessoa.id] = None

        if hasattr(pessoa, "pessoa_vinculada_identificacao") and pessoa.pessoa_vinculada_identificacao.forma_prestacao_servico:
            forma_servico = pessoa.pessoa_vinculada_identificacao.forma_prestacao_servico.abreviatura

            if forma_servico in ["RV", "RC", "RCE"] and hasattr(pessoa, "pessoa_vinculada_gestao_contratual"):
                gestao_contratual = pessoa.pessoa_vinculada_gestao_contratual

                if gestao_contratual.regime_inicial == "RV" and forma_servico == "RV":
                    contrato_fim[pessoa.id] = gestao_contratual.inicio_rv_fim_quinto_contrato
                elif gestao_contratual.regime_inicial == "RC" and forma_servico == "RC":
                    contrato_fim[pessoa.id] = gestao_contratual.inicio_rc_fim_quinto_contrato

    # ============================================================
    # Dispensas de escala
    # ============================================================
    dispensas = {}

    if escala_selecionada and dias:
        for vinculo in vinculacoes:
            user = vinculo.pessoa_vinculada.user if vinculo.pessoa_vinculada else None
            if not user:
                continue

            dispensas_qs = PessoaVinculadaEscalasServicoDispensas.objects.filter(
                escalamento=vinculo,
                dispensa_data_inicio__lte=data_fim_filtro,
                dispensa_data_fim__gte=data_inicio_filtro,
            )

            for dispensa in dispensas_qs:
                total_dias_dispensa = (dispensa.dispensa_data_fim - dispensa.dispensa_data_inicio).days + 1

                for offset in range(total_dias_dispensa):
                    dia = dispensa.dispensa_data_inicio + timedelta(days=offset)

                    if dia not in dias:
                        continue

                    if user not in dispensas:
                        dispensas[user] = {}

                    dispensas[user][dia] = {
                        "inicio": dispensa.dispensa_data_inicio,
                        "fim": dispensa.dispensa_data_fim,
                    }

    # ============================================================
    # Contexto
    # ============================================================
    tem_filtros_base = bool(escala_selecionada and len(meses_selecionados) <= 3)
    total_pessoas = len(pessoas)

    context = {
        "hoje": hoje,

        "int_minimo_graduados": int_minimo_graduados,
        "int_minimo_pracas": int_minimo_pracas,
        "minimo_graduados": minimo_graduados,
        "minimo_pracas": minimo_pracas,
        "minimo_percentagem": minimo_percentagem,

        "dados": dados,
        "periodos_ausencia": periodos_ausencia,
        "periodos_por_dia": periodos_por_dia,
        "contrato_fim": contrato_fim,
        "dispensas": dispensas,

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

        "ferias_fnd": ferias_fnd,
        "dispensa_escala": dispensa_escala,

        "escalas_disponiveis": escalas_disponiveis,
        "escala_selecionada_id": escala_selecionada_id,
        "escala_selecionada": escala_selecionada,
        "escala_foi_filtrada": escala_foi_filtrada,
        "escala_label": escala_label,

        "tem_filtros_base": tem_filtros_base,
        "total_pessoas": total_pessoas,
    }

    context.update({
        "tipo_vista": "servico_externo",
        "titulo_pagina": "Planeamento Anual de Férias - Serviço Externo",
    })

    return render(
        request,
        "gestao/pesquisas/previsao_efetivo/ferias/planeamento_anual_ferias_imprimir.html",
        context,
    )

