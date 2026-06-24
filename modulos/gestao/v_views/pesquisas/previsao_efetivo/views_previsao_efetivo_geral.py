from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.filters import *
from modulos.gestao.decorators import *
from django.db.models import Q
from modulos.administracao.models import PostosCategoriasCivisFiltros, CategoriasMilitares
from datetime import date, timedelta
import calendar


@login_required(login_url="/login/")
@user_passes_test(admin_pesquisas_previsao_efetivo_geral, login_url='/acesso_negado/')
def previsao_efetivo_geral_imprimir(request):
    """
    Previsão do efetivo - Geral.

    Versão ajustada para usar o mesmo modelo gráfico do Planeamento Anual de Férias,
    mantendo as regras específicas desta previsão:
    - máximo de 2 meses;
    - filtros por postos/categorias;
    - filtros por subunidade e orgânico/não orgânico;
    - filtro por qualificação;
    - quadradinhos com title do período: Tipo de ausência/licença - De dd/mm/aaaa até dd/mm/aaaa.
    """

    params = request.POST if request.method == "POST" else request.GET
    hoje = date.today()

    def parametro_ativo(nome):
        valor = params.get(nome)
        return valor is not None and valor != ""

    def obter_tipo_situacao(situacao_diaria):
        """
        Devolve o texto a apresentar no title dos quadradinhos.

        Regra:
        - usa situacao_diaria.situacao como base;
        - junta situacao_diaria.tipo quando existir;
        - se não existir tipo, mostra apenas a situação.

        Exemplo:
        situacao = "Licença"
        tipo = "Para Férias"
        resultado = "Licença Para Férias"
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
    # Postos / Categorias
    # ============================================================
    """
    Os postos/categorias apresentados no filtro são definidos no admin através do model
    PostosCategoriasCivisFiltros.

    A divisão por grupos é feita assim:
    - Oficiais, Sargentos e Praças: através do model CategoriasMilitares, pela relação
      ManyToMany CategoriasMilitares.postos_categorias_civis;
    - Civis: todos os postos/categorias que estão em PostosCategoriasCivisFiltros,
      mas que não pertencem a Oficiais, Sargentos ou Praças.

    Não existe grupo "Outros". Se não for Oficial, Sargento ou Praça, entra em Civis.
    """

    def normalizar_texto(valor):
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

    def obter_key_categoria_militar(categoria):
        """
        Devolve a key interna do grupo com base no extenso/abreviatura
        da Categoria Militar.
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

    # Mapa: id do PostosCategoriasCivis -> grupo militar.
    # Exemplo: posto.id 10 -> "oficiais".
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

        grupo_key = mapa_posto_para_grupo_militar.get(posto.id, "civis")

        # Não existe grupo "Outros".
        # Regra pedida: se o posto/categoria não estiver ligado a Oficiais,
        # Sargentos ou Praças no model CategoriasMilitares, entra automaticamente em Civis.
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

    # Variáveis antigas mantidas para compatibilidade com código/template que ainda as use.
    # Mesmo sendo antigas, agora só ficam ativas se a respetiva abreviatura existir
    # no PostosCategoriasCivisFiltros e tiver sido selecionada.
    cor = "Cor" if "Cor" in postos_selecionados else "NCor"
    tcor = "TCor" if "TCor" in postos_selecionados else "NTCor"
    maj = "Maj" if "Maj" in postos_selecionados else "NMaj"
    cap = "Cap" if "Cap" in postos_selecionados else "NCap"
    ten = "Ten" if "Ten" in postos_selecionados else "NTen"
    alf = "Alf" if "Alf" in postos_selecionados else "NAlf"
    aspof = "AspOf" if "AspOf" in postos_selecionados else "NAspOf"

    smor = "SMor" if "SMor" in postos_selecionados else "NSMor"
    sch = "SCh" if "SCh" in postos_selecionados else "NSCh"
    saj = "SAj" if "SAj" in postos_selecionados else "NSAj"
    prsarg = "1Sarg" if "1Sarg" in postos_selecionados else "N1Sarg"
    sesarg = "2Sarg" if "2Sarg" in postos_selecionados else "N2Sarg"
    furr = "Furr" if "Furr" in postos_selecionados else "NFurr"
    sefurr = "2Furr" if "2Furr" in postos_selecionados else "N2Furr"

    cbmor = "CbMor" if "CbMor" in postos_selecionados else "NCbMor"
    cbsec = "CbSec" if "CbSec" in postos_selecionados else "NCbSec"
    cbadj = "CbAdj" if "CbAdj" in postos_selecionados else "NCbAdj"
    prcb = "1Cb" if "1Cb" in postos_selecionados else "N1Cb"
    secb = "2Cb" if "2Cb" in postos_selecionados else "N2Cb"
    sold = "Sold" if "Sold" in postos_selecionados else "NSold"

    asstec = "AssTec" if "AssTec" in postos_selecionados else "NAssTec"
    assop = "AssOp" if "AssOp" in postos_selecionados else "NAssOp"
    tia = "TIA" if "TIA" in postos_selecionados else "NTIA"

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
        selecionado = parametro_ativo(param)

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

    feriados = list(FeriadosGlobal.objects.filter(data__year=ano_selecionado).values_list("data", flat=True))
    bissexto = 1 if calendar.isleap(ano_selecionado) else 0

    total_dias_meses = sum(calendar.monthrange(ano_selecionado, int(mes))[1] for mes in meses_selecionados)
    tit_colspan = total_dias_meses + 1

    meses_label = ", ".join([nomes_meses.get(mes, mes) for mes in meses_selecionados])

    # ============================================================
    # Qualificações
    # ============================================================
    qualificacao = params.get("get_qualificacao", "")
    if qualificacao is None:
        qualificacao = ""
    qualificacao = str(qualificacao).strip()

    qualif_ofi_qp = QualificacoesOficiaisQP.objects.all()
    qualif_sar_qp = QualificacoesSargentosQP.objects.all()
    qualif_pra_qp = QualificacoesPracasQP.objects.all()
    qualif_ofi_rv_rc = QualificacoesOficiaisRCRV.objects.all()
    qualif_sar_rv_rc = QualificacoesSargentosRCRV.objects.all()
    qualif_pra_rv_rc = QualificacoesPracasRCRV.objects.all()

    # ============================================================
    # Labels do cabeçalho
    # ============================================================
    postos_label_partes = []
    for grupo in grupos_postos:
        selecionados_grupo = [p["abreviatura"] for p in grupo["postos"] if p["selecionado"]]
        if len(selecionados_grupo) == len(grupo["postos"]):
            postos_label_partes.append(grupo["titulo"])
        elif selecionados_grupo:
            postos_label_partes.extend(selecionados_grupo)

    postos_label = ", ".join(postos_label_partes) if postos_label_partes else "Sem postos/categorias selecionados"

    subunidades_label = ", ".join([
        sub["label"]
        for sub in subunidades
        if sub["selecionado"]
    ]) if subunidades_selecionadas else "Sem subunidades selecionadas"

    if organico_sim is False and organico_nao is False:
        organico_label = "Orgânico"
    elif organico_sim is True and organico_nao is True:
        organico_label = "Não Orgânico"
    else:
        organico_label = "Geral"

    qualificacao_label = qualificacao if qualificacao else "Todas as qualificações"

    # ============================================================
    # Query principal
    # ============================================================
    dados = {}
    periodos_por_dia = {}
    pessoas = User.objects.none()

    tem_filtros_base = bool(
        postos_selecionados
        and subunidades_selecionadas
        and len(meses_selecionados) <= 2
    )

    if tem_filtros_base:
        filtro_qualificacao = Q()

        if qualificacao:
            filtro_qualificacao = (
                Q(pessoa_vinculada_carreira_qualificacao__qualificacao_oficial_qp__extenso=qualificacao) |
                Q(pessoa_vinculada_carreira_qualificacao__qualificacao_sargento_qp__extenso=qualificacao) |
                Q(pessoa_vinculada_carreira_qualificacao__qualificacao_praca_qp__extenso=qualificacao) |
                Q(pessoa_vinculada_carreira_qualificacao__qualificacao_oficial_rc_rv__extenso=qualificacao) |
                Q(pessoa_vinculada_carreira_qualificacao__qualificacao_sargento_rc_rv__extenso=qualificacao) |
                Q(pessoa_vinculada_carreira_qualificacao__qualificacao_praca_rc_rv__extenso=qualificacao)
            )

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
                filtro_qualificacao &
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

    data_inicio_filtro = min(dias) if dias else date(ano_selecionado, 1, 1)
    data_fim_filtro = max(dias) if dias else date(ano_selecionado, 12, 31)

    for pessoa in pessoas:
        dados[pessoa] = []
        periodos_por_dia[pessoa] = {}

        periodos = (
            PessoaVinculadaSituacaoDiariaIndividual.objects
            .filter(
                Q(user=pessoa) &
                Q(data_hora_inicio__date__lte=data_fim_filtro) &
                Q(data_hora_fim__date__gte=data_inicio_filtro) &
                Q(anulado=False) &
                Q(transitar=False) &
                ~Q(situacao_diaria__presente="True")
            )
            .select_related("artigo", "situacao_diaria")
            .order_by("data_hora_inicio", "data_hora_fim")
        )

        for periodo in periodos:
            inicio = periodo.data_hora_inicio.date()
            fim_real = periodo.data_hora_fim.date()
            mesmo_dia = inicio == fim_real

            # Regra do title:
            # - se a situação começa e acaba no mesmo dia, o title mostra esse mesmo dia no início e no fim;
            # - nos restantes casos mantém-se a lógica anterior de retirar 1 dia ao fim real,
            #   porque muitos registos fecham tecnicamente no dia seguinte.
            if mesmo_dia:
                fim_title = fim_real
            else:
                fim_title = fim_real - timedelta(days=1)

                # Segurança para nunca aparecer um fim anterior ao início.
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
            title_periodo = f"{tipo_licenca} - De {inicio_title.strftime('%d/%m/%Y')} até {fim_title.strftime('%d/%m/%Y')}"

            for dia in dias:
                comeca_ao_fim_do_dia = (
                    periodo.data_hora_inicio.hour == 14 and periodo.data_hora_inicio.minute in [0, 30] or
                    periodo.data_hora_inicio.hour == 15 and periodo.data_hora_inicio.minute in [0, 30] or
                    periodo.data_hora_inicio.hour == 16 and periodo.data_hora_inicio.minute in [0, 30] or
                    periodo.data_hora_inicio.hour == 17 and periodo.data_hora_inicio.minute == 0
                )

                marcar_dia = False

                if inicio == dia:
                    # Se começa e acaba no mesmo dia, esse dia deve aparecer sempre com quadradinho.
                    # A exceção das 14h/15h/16h/17h só se aplica a ausências que continuam para outro dia.
                    if mesmo_dia:
                        marcar_dia = True
                    elif not comeca_ao_fim_do_dia:
                        marcar_dia = True

                elif inicio < dia < fim_real:
                    marcar_dia = True

                if marcar_dia and dia not in dados[pessoa]:
                    dados[pessoa].append(dia)

                if inicio <= dia <= fim_real:
                    novo_periodo = {
                        "inicio_ajustado": inicio_title,
                        "fim_ajustado": fim_title,
                        "codigo": periodo.artigo.codigo_artigo if periodo.artigo else "",
                        "tipo": periodo.situacao_diaria.tipo if periodo.situacao_diaria else "",
                        "tipo_licenca": tipo_licenca,
                        "title_periodo": title_periodo,
                        "mesmo_dia": mesmo_dia,
                        "prioridade_title": 2 if mesmo_dia else 1,
                    }

                    periodo_existente = periodos_por_dia[pessoa].get(dia)

                    # Se houver mais do que uma situação no mesmo dia, damos prioridade
                    # à situação que começa e acaba nesse mesmo dia, para evitar que o title
                    # seja substituído por outro período mais longo.
                    if (
                        not periodo_existente or
                        novo_periodo["prioridade_title"] >= periodo_existente.get("prioridade_title", 0)
                    ):
                        periodos_por_dia[pessoa][dia] = novo_periodo

    context = {
        "hoje": hoje,
        "qualificacao": qualificacao,
        "qualificacao_label": qualificacao_label,

        "qualif_ofi_qp": qualif_ofi_qp,
        "qualif_sar_qp": qualif_sar_qp,
        "qualif_pra_qp": qualif_pra_qp,
        "qualif_ofi_rv_rc": qualif_ofi_rv_rc,
        "qualif_sar_rv_rc": qualif_sar_rv_rc,
        "qualif_pra_rv_rc": qualif_pra_rv_rc,

        "int_minimo_graduados": int_minimo_graduados,
        "int_minimo_pracas": int_minimo_pracas,
        "minimo_graduados": minimo_graduados,
        "minimo_pracas": minimo_pracas,

        "dados": dados,
        "periodos_por_dia": periodos_por_dia,
        "total_pessoas": len(dados),
        "tem_filtros_base": tem_filtros_base,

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

        "grupos_postos": grupos_postos,
        "subunidades": subunidades,
        "postos_selecionados": postos_selecionados,
        "subunidades_selecionadas": subunidades_selecionadas,

        "postos_label": postos_label,
        "subunidades_label": subunidades_label,
        "organico_label": organico_label,

        "oficiais_ou": oficiais_ou,
        "oficiais_e": oficiais_e,
        "sargentos_ou": sargentos_ou,
        "sargentos_e": sargentos_e,
        "pracas_ou": pracas_ou,
        "pracas_e": pracas_e,
        "civis_ou": civis_ou,
        "civis_e": civis_e,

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
    }

    return render(
        request,
        "gestao/pesquisas/previsao_efetivo/geral/previsao_efetivo_geral.html",
        context,
    )
