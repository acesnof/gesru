from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q
from django.utils import timezone
import datetime as dt
from datetime import timedelta

from modulos.gestao.filters import *
from modulos.permissoes import admin_btm_ctmap_secretaria

ARTIGO_DIA_UTIL_ANTERIOR = "Artigo referidos a toque de ordem do dia útil anterior"
ARTIGO_SEM_FDS_FERIADOS = "Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)"
ARTIGO_CONTAGEM_SEGUIDA = "Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)"


@login_required(login_url="/login/")
@user_passes_test(admin_btm_ctmap_secretaria, login_url='/acesso_negado/')
def btm_ctmap_situacoes_diarias_mapa_diario(request):
    subun_btm_ctmap = 1

    data = request.GET.get("data")
    if data:
        data_convertida = dt.datetime.strptime(data, "%d/%m/%Y %H:%M")
        if timezone.is_naive(data_convertida):
            data_convertida = timezone.make_aware(data_convertida)
    else:
        data_convertida = timezone.localtime()

    hoje = data_convertida.date()
    agora = timezone.localtime()
    previsao = hoje > agora.date()
    data_convertida_dezembro = hoje.month == 12

    feriados_anuais = FeriadosGlobal.objects.all()
    feriados = set(FeriadosGlobal.objects.values_list("data", flat=True))

    def e_dia_util(dia):
        return dia.weekday() < 5 and dia not in feriados

    def dia_util_anterior(dia):
        dia = dia - timedelta(days=1)
        while not e_dia_util(dia):
            dia = dia - timedelta(days=1)
        return dia

    def datas_entre(inicio, fim):
        """
        Devolve lista de datas entre inicio e fim, inclusive.
        """
        datas = []
        atual = inicio
        while atual <= fim:
            datas.append(atual)
            atual += timedelta(days=1)
        return datas

    dia_feriado = hoje in feriados
    fim_de_semana = hoje.weekday() in [5, 6]
    mapa_e_dia_util = e_dia_util(hoje)

    dia_anterior_feriado = (hoje - timedelta(days=1)) in feriados
    dia_posterior_feriado = (hoje + timedelta(days=1)) in feriados

    if mapa_e_dia_util:
        ultimo_mapa = dia_util_anterior(hoje)

        # Datas que não tiveram mapa desde o último mapa diário até hoje.
        # Exemplo: se hoje é terça e segunda foi feriado, apanha sábado, domingo, segunda e terça.
        datas_desde_ultimo_mapa = datas_entre(ultimo_mapa + timedelta(days=1), hoje)

        # Para artigos que são publicados no dia útil seguinte ao toque.
        # Exemplo: segunda normal apanha sexta.
        datas_toque_dia_util_anterior = datas_entre(ultimo_mapa, hoje - timedelta(days=1))

        datas_inicio_mesmo_dia = [hoje]
        datas_apresentacao = datas_desde_ultimo_mapa
        datas_inicio_contagem_seguida = datas_desde_ultimo_mapa
        datas_inicio_cit = datas_desde_ultimo_mapa
    else:
        ultimo_mapa = None
        datas_desde_ultimo_mapa = []
        datas_toque_dia_util_anterior = []
        datas_inicio_mesmo_dia = []
        datas_apresentacao = []
        datas_inicio_contagem_seguida = []
        datas_inicio_cit = []

    segunda_feira_normal = mapa_e_dia_util and hoje.isoweekday() == 1 and (hoje - timedelta(days=3)) not in feriados
    terca_feira_normal = mapa_e_dia_util and hoje.isoweekday() == 2 and (hoje - timedelta(days=1)) not in feriados
    quarta_feira_normal = mapa_e_dia_util and hoje.isoweekday() == 3 and (hoje - timedelta(days=1)) not in feriados
    quinta_feira_normal = mapa_e_dia_util and hoje.isoweekday() == 4 and (hoje - timedelta(days=1)) not in feriados
    sexta_feira_normal = mapa_e_dia_util and hoje.isoweekday() == 5 and (hoje - timedelta(days=1)) not in feriados

    segunda_feira_e_sexta_feira_foi_feriado = mapa_e_dia_util and hoje.isoweekday() == 1 and (hoje - timedelta(days=3)) in feriados
    terca_feira_e_segunda_feira_foi_feriado = mapa_e_dia_util and hoje.isoweekday() == 2 and (hoje - timedelta(days=1)) in feriados
    quarta_feira_e_terca_feira_foi_feriado = mapa_e_dia_util and hoje.isoweekday() == 3 and (hoje - timedelta(days=1)) in feriados
    quinta_feira_e_quarta_feira_foi_feriado = mapa_e_dia_util and hoje.isoweekday() == 4 and (hoje - timedelta(days=1)) in feriados
    sexta_feira_e_quinta_feira_foi_feriado = mapa_e_dia_util and hoje.isoweekday() == 5 and (hoje - timedelta(days=1)) in feriados

    sexta_feira_e_segunda_feira_e_feriado = mapa_e_dia_util and hoje.isoweekday() == 5 and (hoje + timedelta(days=3)) in feriados

    estados_validos = [
        "Ativo",
        "Adido",
        "Adido Permanente",
        "Soldado Recruta",
    ]

    ordem_antiguidade = "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa"

    base_pessoas_q = (
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=estados_validos)
    )


    def pessoas_base():
        return PessoaVinculada.objects.filter(base_pessoas_q)

    base_situacoes_q = (
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=estados_validos) &
            Q(anulado=False) &
            Q(transitar=False)
    )

    def qs_situacoes():
        return (
            PessoaVinculadaSituacaoDiariaIndividual.objects
            .select_related(
                "user",
                "user__pessoa_vinculada",
                "user__pessoa_vinculada_identificacao",
                "user__pessoa_vinculada_colocacao",
                "user__pessoa_vinculada_carreira_qualificacao",
                "situacao_diaria",
                "artigo",
            )
            .filter(base_situacoes_q)
            .order_by(ordem_antiguidade)
        )

    def qs_licencas():
        qs = qs_situacoes().filter(situacao_diaria__situacao="Licença")
        if not previsao:
            qs = qs.filter(verificacao=True)
        return qs

    def qs_licencas_por_artigo(observacoes, continuacao=None):
        qs = qs_licencas().filter(artigo__observacoes=observacoes)
        if continuacao is not None:
            qs = qs.filter(continuacao_licenca=continuacao)
        return qs

    def qs_cit():
        return qs_situacoes().filter(situacao_diaria__codigo_situacao="CIT1")

    def qs_baixa_hospitalar():
        return qs_situacoes().filter(situacao_diaria__codigo_situacao="BH01")

    def por_data_inicio(qs, datas):
        if not datas:
            return qs.none()
        return qs.filter(data_hora_inicio__date__in=datas)

    def por_data_fim(qs, datas):
        if not datas:
            return qs.none()
        return qs.filter(data_hora_fim__date__in=datas)

    # ---------------------------------------------------------------------
    # LICENÇAS - Artigo referido a toque de ordem do dia útil anterior
    # ---------------------------------------------------------------------

    licencas_toque_inicio = por_data_inicio(
        qs_licencas_por_artigo(ARTIGO_DIA_UTIL_ANTERIOR, continuacao=False),
        datas_toque_dia_util_anterior,
    )

    lancamento_os_licencas_inicio_to_dia_util_anterior = licencas_toque_inicio
    lancamento_os_licencas_inicio_to_dia_util_anterior_feriado = licencas_toque_inicio
    lancamento_os_licencas_inicio_to_dia_util_anterior_sexta_feira = licencas_toque_inicio
    lancamento_os_licencas_inicio_to_dia_util_anterior_quinta_e_sexta_feira_feriado = licencas_toque_inicio

    lancamento_os_licencas_inicio_to_dia_util_anterior_continuacao = por_data_inicio(
        qs_licencas_por_artigo(ARTIGO_DIA_UTIL_ANTERIOR, continuacao=True),
        datas_desde_ultimo_mapa,
    )

    lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao = por_data_fim(
        qs_licencas_por_artigo(ARTIGO_DIA_UTIL_ANTERIOR, continuacao=False),
        datas_apresentacao,
    )

    lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao_continuacao = por_data_fim(
        qs_licencas_por_artigo(ARTIGO_DIA_UTIL_ANTERIOR, continuacao=True),
        datas_apresentacao,
    )

    # ---------------------------------------------------------------------
    # LICENÇAS - Iniciam às 08h30 do 1.º dia útil da licença
    # Não contam sábados, domingos nem feriados
    # ---------------------------------------------------------------------

    licencas_sem_fds_inicio = por_data_inicio(
        qs_licencas_por_artigo(ARTIGO_SEM_FDS_FERIADOS, continuacao=False),
        datas_inicio_mesmo_dia,
    )

    licencas_sem_fds_apresentacao = por_data_fim(
        qs_licencas_por_artigo(ARTIGO_SEM_FDS_FERIADOS, continuacao=False),
        datas_apresentacao,
    )

    lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_inicio = licencas_sem_fds_inicio
    lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao = licencas_sem_fds_apresentacao
    lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_feira = licencas_sem_fds_apresentacao
    lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_sexta_feriado = licencas_sem_fds_apresentacao
    lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_dia_anterior_feriado = licencas_sem_fds_apresentacao

    # ---------------------------------------------------------------------
    # LICENÇAS - Contagem seguida
    # Contam sábados, domingos e feriados, mas só são publicadas no mapa útil
    # ---------------------------------------------------------------------

    licencas_contagem_seguida_inicio = por_data_inicio(
        qs_licencas_por_artigo(ARTIGO_CONTAGEM_SEGUIDA, continuacao=False),
        datas_inicio_contagem_seguida,
    )

    licencas_contagem_seguida_apresentacao = por_data_fim(
        qs_licencas_por_artigo(ARTIGO_CONTAGEM_SEGUIDA, continuacao=False),
        datas_apresentacao,
    )

    lancamento_os_licenca_mesmo_dia_contagem_seguidos = licencas_contagem_seguida_inicio
    lancamento_os_licenca_mesmo_dia_contagem_seguidos_feriado = licencas_contagem_seguida_inicio
    lancamento_os_licenca_mesmo_dia_contagem_seguidos_sexta_feira = licencas_contagem_seguida_inicio
    lancamento_os_licenca_mesmo_dia_contagem_seguidos_quinta_e_sexta_feira_feriado = licencas_contagem_seguida_inicio

    lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao = licencas_contagem_seguida_apresentacao
    lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_feira = licencas_contagem_seguida_apresentacao
    lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_sexta_feriado = licencas_contagem_seguida_apresentacao
    lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_dia_anterior_feriado = licencas_contagem_seguida_apresentacao

    # ---------------------------------------------------------------------
    # CIT
    # ---------------------------------------------------------------------

    cit_inicio = por_data_inicio(qs_cit(), datas_inicio_cit)
    cit_apresentacao = por_data_fim(qs_cit(), datas_apresentacao)

    lancamento_os_cit_inicio_segunda_feira = cit_inicio
    lancamento_os_cit_inicio_sexta_feira_ou_segunda_feira_feriado = cit_inicio
    lancamento_os_cit_inicio_normal = cit_inicio
    lancamento_os_cit_inicio_dia_anterior_feriado = cit_inicio

    lancamento_os_cit_apresentacao = cit_apresentacao
    lancamento_os_cit_apresentacao_segunda_feira = cit_apresentacao
    lancamento_os_cit_apresentacao_segunda_sexta_feriado = cit_apresentacao
    lancamento_os_cit_apresentacao_dia_anterior_feriado = cit_apresentacao

    # ---------------------------------------------------------------------
    # Baixa Hospitalar
    # ---------------------------------------------------------------------

    lancamento_os_baixa_hospitalar_inicio = por_data_inicio(
        qs_baixa_hospitalar(),
        datas_desde_ultimo_mapa,
    )

    lancamento_os_baixa_hospitalar_apresentacao = por_data_fim(
        qs_baixa_hospitalar(),
        datas_apresentacao,
    )

    # ---------------------------------------------------------------------
    # Anexos
    # ---------------------------------------------------------------------

    anexo_licencas = any([
        lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao.exists(),
        lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao_continuacao.exists(),
        lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao.exists(),
        lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao.exists(),
        lancamento_os_cit_apresentacao.exists(),
    ])

    anexo_cit = any([
        lancamento_os_cit_inicio_segunda_feira.exists(),
        lancamento_os_cit_inicio_sexta_feira_ou_segunda_feira_feriado.exists(),
        lancamento_os_cit_inicio_normal.exists(),
        lancamento_os_cit_inicio_dia_anterior_feriado.exists(),
    ])

    inicio = any([
        lancamento_os_licencas_inicio_to_dia_util_anterior.exists(),
        lancamento_os_licencas_inicio_to_dia_util_anterior_continuacao.exists(),
        lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_inicio.exists(),
        lancamento_os_licenca_mesmo_dia_contagem_seguidos.exists(),
        lancamento_os_cit_inicio_normal.exists(),
        lancamento_os_baixa_hospitalar_inicio.exists(),
    ])

    apresentacao = any([
        lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao.exists(),
        lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao_continuacao.exists(),
        lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao.exists(),
        lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao.exists(),
        lancamento_os_cit_apresentacao.exists(),
        lancamento_os_baixa_hospitalar_apresentacao.exists(),
    ])

    # ---------------------------------------------------------------------
    # Efetivo, indisponíveis, refeições e serviços
    # Otimizado sem alterar a lógica das contas antigas.
    # ---------------------------------------------------------------------

    CAMPO_SITUACAO = "user__pessoa_vinculada_situacao_diaria_individual__"
    CAMPO_CODIGO_SITUACAO = CAMPO_SITUACAO + "situacao_diaria__codigo_situacao"
    CAMPO_NOME_SITUACAO = CAMPO_SITUACAO + "situacao_diaria__situacao"
    CAMPO_INICIO = CAMPO_SITUACAO + "data_hora_inicio"
    CAMPO_FIM = CAMPO_SITUACAO + "data_hora_fim"
    CAMPO_ANULADO = CAMPO_SITUACAO + "anulado"
    CAMPO_TRANSITAR = CAMPO_SITUACAO + "transitar"
    CAMPO_VERIFICACAO = CAMPO_SITUACAO + "verificacao"

    def q_categoria(categoria):
        """
        Base de militares da BTm/CTmAp por categoria.

        Usa o mesmo filtro base já definido acima:
        - não administrativos;
        - Regimento de Transmissões;
        - subunidade BTm/CTmAp;
        - situação atual dentro dos estados válidos.
        """
        return (
                base_pessoas_q &
                Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso=categoria)
        )

    def q_situacao_atual(valor):
        return Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual=valor)

    def q_situacao_atual_adidos():
        return (
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")
        )

    def q_periodo_ativo():
        """
        Situação ativa no momento filtrado.
        Mantém a regra antiga:
        data_hora_inicio <= data_convertida
        data_hora_fim > data_convertida
        """
        return (
                Q(**{f"{CAMPO_INICIO}__lte": data_convertida}) &
                Q(**{f"{CAMPO_FIM}__gt": data_convertida})
        )

    def q_codigo_situacao(codigo):
        return Q(**{CAMPO_CODIGO_SITUACAO: codigo})

    def q_codigos_situacao(codigos):
        return Q(**{f"{CAMPO_CODIGO_SITUACAO}__in": codigos})

    def q_nome_situacao(nome):
        return Q(**{CAMPO_NOME_SITUACAO: nome})

    def q_nomes_situacao(nomes):
        return Q(**{f"{CAMPO_NOME_SITUACAO}__in": nomes})

    def pessoas_qs(categoria, *filtros):
        """
        QuerySet base para uma categoria, recebendo filtros Q adicionais.

        Importante:
        - não usa distinct(), porque a view antiga também não usava nestas contas;
        - não acrescenta anulado/transitar nas situações que a view antiga não filtrava;
        - preserva os códigos de situação antigos.
        """
        filtro_final = q_categoria(categoria)

        for filtro in filtros:
            filtro_final &= filtro

        return PessoaVinculada.objects.filter(filtro_final)

    def contar_pessoas(categoria, *filtros):
        return pessoas_qs(categoria, *filtros).count()

    def contar_licencas_ativas(categoria):
        """
        Conta licenças ativas.

        Mantém a regra antiga:
        - em previsão, não exige verificação;
        - fora de previsão, exige verificação=True;
        - filtra anulado=False e transitar=False.
        """
        filtro_licenca = (
                q_nome_situacao("Licença") &
                Q(**{CAMPO_ANULADO: False}) &
                Q(**{CAMPO_TRANSITAR: False}) &
                q_periodo_ativo()
        )

        if not previsao:
            filtro_licenca &= Q(**{CAMPO_VERIFICACAO: True})

        return contar_pessoas(categoria, filtro_licenca)

    def calcular_categoria(categoria, codigos_entram_servico):
        """
        Calcula o bloco completo de efetivo, indisponíveis e refeições
        para Oficiais, Sargentos ou Praças.

        As fórmulas das refeições são as da view antiga:
        3.ª e 1.ª refeição:
            Soldado Recruta + Entram Serviço + Cursos/Estágios
            + Presos/Detidos + Doentes/Convalescentes na Unidade

        2.ª refeição:
            Efetivo Total - Diligência - Ausentes S/L
            - Doentes/Convalescentes - Licença
            + Doentes/Convalescentes na Unidade
        """
        efetivo_organico = contar_pessoas(categoria, q_situacao_atual("Ativo"))
        efetivo_adidos = contar_pessoas(categoria, q_situacao_atual_adidos())
        efetivos_sold_recruta = contar_pessoas(categoria, q_situacao_atual("Soldado Recruta"))
        efetivo_total = contar_pessoas(categoria)

        indisponiveis_diligencia = contar_pessoas(
            categoria,
            q_nomes_situacao(["Diligência", "Guia de Marcha"]),
            q_periodo_ativo(),
        )

        indisponiveis_ausentes_sl = contar_pessoas(
            categoria,
            q_codigo_situacao("ASL01"),
            q_periodo_ativo(),
        )

        indisponiveis_doentes_convalescentes = contar_pessoas(
            categoria,
            q_codigos_situacao(["CO01", "CO02", "CIT1", "BH01"]),
            q_periodo_ativo(),
        )

        indisponiveis_doentes_convalescentes_unidade = contar_pessoas(
            categoria,
            q_codigo_situacao("CO01"),
            q_periodo_ativo(),
        )

        indisponiveis_licenca = contar_licencas_ativas(categoria)

        indisponiveis_entram_servico = contar_pessoas(
            categoria,
            q_codigos_situacao(codigos_entram_servico),
            q_periodo_ativo(),
        )

        indisponiveis_cursos_estagios = contar_pessoas(
            categoria,
            q_codigo_situacao("CE01"),
            q_periodo_ativo(),
        )

        indisponiveis_presos_detidos = contar_pessoas(
            categoria,
            q_codigo_situacao("PRDT"),
            q_periodo_ativo(),
        )

        indisponiveis_total = (
                indisponiveis_diligencia +
                indisponiveis_ausentes_sl +
                indisponiveis_doentes_convalescentes +
                indisponiveis_licenca +
                indisponiveis_entram_servico +
                indisponiveis_cursos_estagios +
                indisponiveis_presos_detidos
        )

        efetivo_disponivel = efetivo_total - indisponiveis_total

        refeicoes_refeitorios_3 = (
                efetivos_sold_recruta +
                indisponiveis_entram_servico +
                indisponiveis_cursos_estagios +
                indisponiveis_presos_detidos +
                indisponiveis_doentes_convalescentes_unidade
        )

        refeicoes_refeitorios_1 = refeicoes_refeitorios_3

        refeicoes_refeitorios_2 = (
                efetivo_total -
                indisponiveis_diligencia -
                indisponiveis_ausentes_sl -
                indisponiveis_doentes_convalescentes -
                indisponiveis_licenca +
                indisponiveis_doentes_convalescentes_unidade
        )

        return {
            "efetivo_organico": efetivo_organico,
            "efetivo_adidos": efetivo_adidos,
            "efetivos_sold_recruta": efetivos_sold_recruta,
            "efetivo_total": efetivo_total,
            "indisponiveis_diligencia": indisponiveis_diligencia,
            "indisponiveis_ausentes_sl": indisponiveis_ausentes_sl,
            "indisponiveis_doentes_convalescentes": indisponiveis_doentes_convalescentes,
            "indisponiveis_doentes_convalescentes_unidade": indisponiveis_doentes_convalescentes_unidade,
            "indisponiveis_licenca": indisponiveis_licenca,
            "indisponiveis_entram_servico": indisponiveis_entram_servico,
            "indisponiveis_cursos_estagios": indisponiveis_cursos_estagios,
            "indisponiveis_presos_detidos": indisponiveis_presos_detidos,
            "indisponiveis_total": indisponiveis_total,
            "efetivo_disponivel": efetivo_disponivel,
            "refeicoes_refeitorios_3": refeicoes_refeitorios_3,
            "refeicoes_refeitorios_1": refeicoes_refeitorios_1,
            "refeicoes_refeitorios_2": refeicoes_refeitorios_2,
        }

    oficiais = calcular_categoria(
        categoria="Oficial",
        codigos_entram_servico=["SI02", "SI022"],
    )

    sargentos = calcular_categoria(
        categoria="Sargento",
        codigos_entram_servico=["SI03", "SI04", "SI022"],
    )

    pracas = calcular_categoria(
        categoria="Praça",
        codigos_entram_servico=["SI05", "SI06", "SI07", "SI08", "SI09", "SI10", "SI11", "SI12"],
    )

    nr_oficiais_efetivo_organico = oficiais["efetivo_organico"]
    nr_oficiais_efetivo_adidos = oficiais["efetivo_adidos"]
    nr_oficiais_efetivos_sold_recruta = oficiais["efetivos_sold_recruta"]
    nr_oficiais_efetivo_total = oficiais["efetivo_total"]
    nr_oficiais_indisponiveis_diligencia = oficiais["indisponiveis_diligencia"]
    nr_oficiais_indisponiveis_ausentes_sl = oficiais["indisponiveis_ausentes_sl"]
    nr_oficiais_indisponiveis_doentes_convalescentes = oficiais["indisponiveis_doentes_convalescentes"]
    nr_oficiais_indisponiveis_licenca = oficiais["indisponiveis_licenca"]
    nr_oficiais_indisponiveis_entram_servico = oficiais["indisponiveis_entram_servico"]
    nr_oficiais_indisponiveis_cursos_estagios = oficiais["indisponiveis_cursos_estagios"]
    nr_oficiais_indisponiveis_presos_detidos = oficiais["indisponiveis_presos_detidos"]
    nr_oficiais_indisponiveis_total = oficiais["indisponiveis_total"]
    nr_oficiais_efetivo_disponivel = oficiais["efetivo_disponivel"]
    oficiais_nr_refeicoes_refeitorios_3 = oficiais["refeicoes_refeitorios_3"]
    oficiais_nr_refeicoes_refeitorios_1 = oficiais["refeicoes_refeitorios_1"]
    oficiais_nr_refeicoes_refeitorios_2 = oficiais["refeicoes_refeitorios_2"]

    nr_sargentos_efetivo_organico = sargentos["efetivo_organico"]
    nr_sargentos_efetivo_adidos = sargentos["efetivo_adidos"]
    nr_sargentos_efetivos_sold_recruta = sargentos["efetivos_sold_recruta"]
    nr_sargentos_efetivo_total = sargentos["efetivo_total"]
    nr_sargentos_indisponiveis_diligencia = sargentos["indisponiveis_diligencia"]
    nr_sargentos_indisponiveis_ausentes_sl = sargentos["indisponiveis_ausentes_sl"]
    nr_sargentos_indisponiveis_doentes_convalescentes = sargentos["indisponiveis_doentes_convalescentes"]
    nr_sargentos_indisponiveis_licenca = sargentos["indisponiveis_licenca"]
    nr_sargentos_indisponiveis_entram_servico = sargentos["indisponiveis_entram_servico"]
    nr_sargentos_indisponiveis_cursos_estagios = sargentos["indisponiveis_cursos_estagios"]
    nr_sargentos_indisponiveis_presos_detidos = sargentos["indisponiveis_presos_detidos"]
    nr_sargentos_indisponiveis_total = sargentos["indisponiveis_total"]
    nr_sargentos_efetivo_disponivel = sargentos["efetivo_disponivel"]
    sargentos_nr_refeicoes_refeitorios_3 = sargentos["refeicoes_refeitorios_3"]
    sargentos_nr_refeicoes_refeitorios_1 = sargentos["refeicoes_refeitorios_1"]
    sargentos_nr_refeicoes_refeitorios_2 = sargentos["refeicoes_refeitorios_2"]

    nr_pracas_efetivo_organico = pracas["efetivo_organico"]
    nr_pracas_efetivo_adidos = pracas["efetivo_adidos"]
    nr_pracas_efetivos_sold_recruta = pracas["efetivos_sold_recruta"]
    nr_pracas_efetivo_total = pracas["efetivo_total"]
    nr_pracas_indisponiveis_diligencia = pracas["indisponiveis_diligencia"]
    nr_pracas_indisponiveis_ausentes_sl = pracas["indisponiveis_ausentes_sl"]
    nr_pracas_indisponiveis_doentes_convalescentes = pracas["indisponiveis_doentes_convalescentes"]
    nr_pracas_indisponiveis_licenca = pracas["indisponiveis_licenca"]
    nr_pracas_indisponiveis_entram_servico = pracas["indisponiveis_entram_servico"]
    nr_pracas_indisponiveis_cursos_estagios = pracas["indisponiveis_cursos_estagios"]
    nr_pracas_indisponiveis_presos_detidos = pracas["indisponiveis_presos_detidos"]
    nr_pracas_indisponiveis_total = pracas["indisponiveis_total"]
    nr_pracas_efetivo_disponivel = pracas["efetivo_disponivel"]
    pracas_nr_refeicoes_refeitorios_3 = pracas["refeicoes_refeitorios_3"]
    pracas_nr_refeicoes_refeitorios_1 = pracas["refeicoes_refeitorios_1"]
    pracas_nr_refeicoes_refeitorios_2 = pracas["refeicoes_refeitorios_2"]

    servico_oficial_dia = pessoas_qs(
        "Oficial",
        q_codigo_situacao("SI02"),
        q_periodo_ativo(),
    )

    servico_cmdt_guarda = pessoas_qs(
        "Sargento",
        q_codigo_situacao("SI04"),
        q_periodo_ativo(),
    )

    servico_sargento_dia = pessoas_qs(
        "Sargento",
        q_codigo_situacao("SI03"),
        q_periodo_ativo(),
    )

    servico_cabo_guarda = pessoas_qs(
        "Praça",
        q_codigo_situacao("SI09"),
        q_periodo_ativo(),
    )

    servico_condutor_dia = pessoas_qs(
        "Praça",
        q_codigo_situacao("SI06"),
        q_periodo_ativo(),
    )

    servico_guarda_policia_ou_reforco = pessoas_qs(
        "Praça",
        q_codigos_situacao(["SI05", "SI10"]),
        q_periodo_ativo(),
    )

    servico_plantao = pessoas_qs(
        "Praça",
        q_codigo_situacao("SI07"),
        q_periodo_ativo(),
    )

    servico_quarteleiro = pessoas_qs(
        "Praça",
        q_codigo_situacao("SI08"),
        q_periodo_ativo(),
    )

    # ---------------------------------------------------------------------
    # Identificação de Presos - Detidos - Convalescentes
    # Só aparece em dias úteis de mapa.
    # ---------------------------------------------------------------------

    if mapa_e_dia_util:
        identificacao_convalescentes = (
            pessoas_base()
            .filter(
                Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao__in=[
                    "CO01",
                    "CO02",
                    "CIT1",
                    "BH01",
                ]),
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida,
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida,
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False,
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False,
            )
            .distinct()
            .order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
        )

        identificacao_presos_detidos = (
            pessoas_base()
            .filter(
                user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="PRDT",
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida,
                user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida,
                user__pessoa_vinculada_situacao_diaria_individual__anulado=False,
                user__pessoa_vinculada_situacao_diaria_individual__transitar=False,
            )
            .distinct()
            .order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
        )
    else:
        identificacao_convalescentes = PessoaVinculada.objects.none()
        identificacao_presos_detidos = PessoaVinculada.objects.none()

    context = {
        "subun_btm_ctmap": subun_btm_ctmap,

        "feriados_anuais": feriados_anuais,
        "hoje": hoje,
        "data_convertida": data_convertida,
        "data_convertida_dezembro": data_convertida_dezembro,

        "dia_feriado": dia_feriado,
        "dia_anterior_feriado": dia_anterior_feriado,
        "dia_posterior_feriado": dia_posterior_feriado,
        "fim_de_semana": fim_de_semana,

        "segunda_feira_normal": segunda_feira_normal,
        "terca_feira_normal": terca_feira_normal,
        "quarta_feira_normal": quarta_feira_normal,
        "quinta_feira_normal": quinta_feira_normal,
        "sexta_feira_normal": sexta_feira_normal,

        "segunda_feira_e_sexta_feira_foi_feriado": segunda_feira_e_sexta_feira_foi_feriado,
        "terca_feira_e_segunda_feira_foi_feriado": terca_feira_e_segunda_feira_foi_feriado,
        "quarta_feira_e_terca_feira_foi_feriado": quarta_feira_e_terca_feira_foi_feriado,
        "quinta_feira_e_quarta_feira_foi_feriado": quinta_feira_e_quarta_feira_foi_feriado,
        "sexta_feira_e_quinta_feira_foi_feriado": sexta_feira_e_quinta_feira_foi_feriado,
        "sexta_feira_e_segunda_feira_e_feriado": sexta_feira_e_segunda_feira_e_feriado,

        "anexo_licencas": anexo_licencas,
        "anexo_cit": anexo_cit,
        "inicio": inicio,
        "apresentacao": apresentacao,

        "nr_oficiais_efetivo_organico": nr_oficiais_efetivo_organico,
        "nr_oficiais_efetivo_adidos": nr_oficiais_efetivo_adidos,
        "nr_oficiais_efetivos_sold_recruta": nr_oficiais_efetivos_sold_recruta,
        "nr_oficiais_efetivo_total": nr_oficiais_efetivo_total,
        "nr_oficiais_indisponiveis_diligencia": nr_oficiais_indisponiveis_diligencia,
        "nr_oficiais_indisponiveis_ausentes_sl": nr_oficiais_indisponiveis_ausentes_sl,
        "nr_oficiais_indisponiveis_doentes_convalescentes": nr_oficiais_indisponiveis_doentes_convalescentes,
        "nr_oficiais_indisponiveis_licenca": nr_oficiais_indisponiveis_licenca,
        "nr_oficiais_indisponiveis_entram_servico": nr_oficiais_indisponiveis_entram_servico,
        "nr_oficiais_indisponiveis_cursos_estagios": nr_oficiais_indisponiveis_cursos_estagios,
        "nr_oficiais_indisponiveis_presos_detidos": nr_oficiais_indisponiveis_presos_detidos,
        "nr_oficiais_indisponiveis_total": nr_oficiais_indisponiveis_total,
        "nr_oficiais_efetivo_disponivel": nr_oficiais_efetivo_disponivel,
        "oficiais_nr_refeicoes_refeitorios_3": oficiais_nr_refeicoes_refeitorios_3,
        "oficiais_nr_refeicoes_refeitorios_1": oficiais_nr_refeicoes_refeitorios_1,
        "oficiais_nr_refeicoes_refeitorios_2": oficiais_nr_refeicoes_refeitorios_2,

        "nr_sargentos_efetivo_organico": nr_sargentos_efetivo_organico,
        "nr_sargentos_efetivo_adidos": nr_sargentos_efetivo_adidos,
        "nr_sargentos_efetivos_sold_recruta": nr_sargentos_efetivos_sold_recruta,
        "nr_sargentos_efetivo_total": nr_sargentos_efetivo_total,
        "nr_sargentos_indisponiveis_diligencia": nr_sargentos_indisponiveis_diligencia,
        "nr_sargentos_indisponiveis_ausentes_sl": nr_sargentos_indisponiveis_ausentes_sl,
        "nr_sargentos_indisponiveis_doentes_convalescentes": nr_sargentos_indisponiveis_doentes_convalescentes,
        "nr_sargentos_indisponiveis_licenca": nr_sargentos_indisponiveis_licenca,
        "nr_sargentos_indisponiveis_entram_servico": nr_sargentos_indisponiveis_entram_servico,
        "nr_sargentos_indisponiveis_cursos_estagios": nr_sargentos_indisponiveis_cursos_estagios,
        "nr_sargentos_indisponiveis_presos_detidos": nr_sargentos_indisponiveis_presos_detidos,
        "nr_sargentos_indisponiveis_total": nr_sargentos_indisponiveis_total,
        "nr_sargentos_efetivo_disponivel": nr_sargentos_efetivo_disponivel,
        "sargentos_nr_refeicoes_refeitorios_3": sargentos_nr_refeicoes_refeitorios_3,
        "sargentos_nr_refeicoes_refeitorios_1": sargentos_nr_refeicoes_refeitorios_1,
        "sargentos_nr_refeicoes_refeitorios_2": sargentos_nr_refeicoes_refeitorios_2,

        "nr_pracas_efetivo_organico": nr_pracas_efetivo_organico,
        "nr_pracas_efetivo_adidos": nr_pracas_efetivo_adidos,
        "nr_pracas_efetivos_sold_recruta": nr_pracas_efetivos_sold_recruta,
        "nr_pracas_efetivo_total": nr_pracas_efetivo_total,
        "nr_pracas_indisponiveis_diligencia": nr_pracas_indisponiveis_diligencia,
        "nr_pracas_indisponiveis_ausentes_sl": nr_pracas_indisponiveis_ausentes_sl,
        "nr_pracas_indisponiveis_doentes_convalescentes": nr_pracas_indisponiveis_doentes_convalescentes,
        "nr_pracas_indisponiveis_licenca": nr_pracas_indisponiveis_licenca,
        "nr_pracas_indisponiveis_entram_servico": nr_pracas_indisponiveis_entram_servico,
        "nr_pracas_indisponiveis_cursos_estagios": nr_pracas_indisponiveis_cursos_estagios,
        "nr_pracas_indisponiveis_presos_detidos": nr_pracas_indisponiveis_presos_detidos,
        "nr_pracas_indisponiveis_total": nr_pracas_indisponiveis_total,
        "nr_pracas_efetivo_disponivel": nr_pracas_efetivo_disponivel,
        "pracas_nr_refeicoes_refeitorios_3": pracas_nr_refeicoes_refeitorios_3,
        "pracas_nr_refeicoes_refeitorios_1": pracas_nr_refeicoes_refeitorios_1,
        "pracas_nr_refeicoes_refeitorios_2": pracas_nr_refeicoes_refeitorios_2,

        "servico_oficial_dia": servico_oficial_dia,
        "servico_cmdt_guarda": servico_cmdt_guarda,
        "servico_sargento_dia": servico_sargento_dia,
        "servico_cabo_guarda": servico_cabo_guarda,
        "servico_condutor_dia": servico_condutor_dia,
        "servico_guarda_policia_ou_reforco": servico_guarda_policia_ou_reforco,
        "servico_plantao": servico_plantao,
        "servico_quarteleiro": servico_quarteleiro,

        "lancamento_os_licencas_inicio_to_dia_util_anterior": lancamento_os_licencas_inicio_to_dia_util_anterior,
        "lancamento_os_licencas_inicio_to_dia_util_anterior_feriado": lancamento_os_licencas_inicio_to_dia_util_anterior_feriado,
        "lancamento_os_licencas_inicio_to_dia_util_anterior_sexta_feira": lancamento_os_licencas_inicio_to_dia_util_anterior_sexta_feira,
        "lancamento_os_licencas_inicio_to_dia_util_anterior_quinta_e_sexta_feira_feriado": lancamento_os_licencas_inicio_to_dia_util_anterior_quinta_e_sexta_feira_feriado,
        "lancamento_os_licencas_inicio_to_dia_util_anterior_continuacao": lancamento_os_licencas_inicio_to_dia_util_anterior_continuacao,
        "lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao": lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao,
        "lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao_continuacao": lancamento_os_licencas_inicio_to_dia_util_anterior_apresentacao_continuacao,

        "lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_inicio": lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_inicio,
        "lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao": lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao,
        "lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_feira": lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_feira,
        "lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_sexta_feriado": lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_segunda_sexta_feriado,
        "lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_dia_anterior_feriado": lancamento_os_licenca_mesmo_dia_contagem_seguidos_sem_feriados_e_fds_apresentacao_dia_anterior_feriado,

        "lancamento_os_licenca_mesmo_dia_contagem_seguidos": lancamento_os_licenca_mesmo_dia_contagem_seguidos,
        "lancamento_os_licenca_mesmo_dia_contagem_seguidos_feriado": lancamento_os_licenca_mesmo_dia_contagem_seguidos_feriado,
        "lancamento_os_licenca_mesmo_dia_contagem_seguidos_sexta_feira": lancamento_os_licenca_mesmo_dia_contagem_seguidos_sexta_feira,
        "lancamento_os_licenca_mesmo_dia_contagem_seguidos_quinta_e_sexta_feira_feriado": lancamento_os_licenca_mesmo_dia_contagem_seguidos_quinta_e_sexta_feira_feriado,
        "lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao": lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao,
        "lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_feira": lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_feira,
        "lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_sexta_feriado": lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_segunda_sexta_feriado,
        "lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_dia_anterior_feriado": lancamento_os_licenca_mesmo_dia_contagem_seguidos_apresentacao_dia_anterior_feriado,

        "lancamento_os_cit_inicio_segunda_feira": lancamento_os_cit_inicio_segunda_feira,
        "lancamento_os_cit_inicio_sexta_feira_ou_segunda_feira_feriado": lancamento_os_cit_inicio_sexta_feira_ou_segunda_feira_feriado,
        "lancamento_os_cit_inicio_normal": lancamento_os_cit_inicio_normal,
        "lancamento_os_cit_inicio_dia_anterior_feriado": lancamento_os_cit_inicio_dia_anterior_feriado,
        "lancamento_os_cit_apresentacao": lancamento_os_cit_apresentacao,
        "lancamento_os_cit_apresentacao_segunda_feira": lancamento_os_cit_apresentacao_segunda_feira,
        "lancamento_os_cit_apresentacao_segunda_sexta_feriado": lancamento_os_cit_apresentacao_segunda_sexta_feriado,
        "lancamento_os_cit_apresentacao_dia_anterior_feriado": lancamento_os_cit_apresentacao_dia_anterior_feriado,

        "lancamento_os_baixa_hospitalar_inicio": lancamento_os_baixa_hospitalar_inicio,
        "lancamento_os_baixa_hospitalar_apresentacao": lancamento_os_baixa_hospitalar_apresentacao,

        "identificacao_convalescentes": identificacao_convalescentes,
        "identificacao_presos_detidos": identificacao_presos_detidos,
    }

    return render(
        request,
        "gestao/comum/situacoes_diarias/documentos/mapa_diario/mapa_diario.html",
        context,
    )
