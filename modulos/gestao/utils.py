from datetime import datetime
from modulos.pessoas.vinculadas.models import SinopsesManuais, GuiasMarchaInternasSinopses, GuiasMarchaExternasSinopses
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User


def obter_ultimo_numero_sinopse():
    ano_atual = datetime.now().year

    # Buscar o último número das SinopsesManuais
    ultima_sinopse_manual = SinopsesManuais.objects.filter(data__year=ano_atual).order_by('-numero').first()
    ultimo_numero_manual = int(ultima_sinopse_manual.numero.split('/')[0]) if ultima_sinopse_manual else 0

    # Buscar o último número das GuiasMarchaInternasSinopses
    ultima_sinopse_interna = GuiasMarchaInternasSinopses.objects.filter(data__year=ano_atual).order_by('-numero').first()
    ultimo_numero_interno = int(ultima_sinopse_interna.numero.split('/')[0]) if ultima_sinopse_interna else 0

    # Buscar o último número das GuiasMarchaExternasSinopses
    ultima_sinopse_externa = GuiasMarchaExternasSinopses.objects.filter(data__year=ano_atual).order_by('-numero').first()
    ultimo_numero_externo = int(ultima_sinopse_externa.numero.split('/')[0]) if ultima_sinopse_externa else 0

    # Determinar o número mais alto entre todas as sinopses
    ultimo_numero_geral = max(ultimo_numero_manual, ultimo_numero_interno, ultimo_numero_externo)

    # Gerar o próximo número
    novo_numero = f"{ultimo_numero_geral + 1:02d}/{ano_atual}"

    return novo_numero


from modulos.pessoas.vinculadas.models import *
import calendar
from datetime import timedelta, time
from datetime import datetime
from django.utils import timezone

MESES_PT = {
    1: "Janeiro", 2: "Fevereiro", 3: "Março", 4: "Abril",
    5: "Maio", 6: "Junho", 7: "Julho", 8: "Agosto",
    9: "Setembro", 10: "Outubro", 11: "Novembro", 12: "Dezembro",
}

DIAS_SEMANA_PT = ["Se", "Te", "Qu", "Qu", "Se", "Sá", "Do"]  # segunda..domingo


def _blank_week():
    days = []
    for idx in range(7):
        days.append({
            "date": None,
            "day": "",
            "in_month": False,
            "is_today": False,
            "is_sat": (idx == 5),
            "is_sun": (idx == 6),
            "is_holiday": False,
            "holidays": [],
            "leave_type": None,
        })
    return {"days": days}


def _build_year_calendar(ano: int, feriados_qs, leave_map=None):
    cal = calendar.Calendar(firstweekday=calendar.MONDAY)

    feriados_por_data = {}
    for f in feriados_qs:
        if not getattr(f, "data", None):
            continue
        feriados_por_data.setdefault(f.data, []).append(f)

    leave_map = leave_map or {}
    today = timezone.localdate()

    meses = []
    for mes in range(1, 13):
        semanas = []

        for week_dates in cal.monthdatescalendar(ano, mes):
            dias = []
            for d in week_dates:
                in_month = (d.month == mes)
                is_sat = (d.weekday() == 5)
                is_sun = (d.weekday() == 6)
                feriados = feriados_por_data.get(d, [])
                is_holiday = (len(feriados) > 0) if in_month else False

                # ✅ férias só dentro do mês (o template dá prioridade a feriados/fds)
                leave_type = leave_map.get(d) if in_month else None

                dias.append({
                    "date": d,
                    "day": d.day if in_month else "",
                    "in_month": in_month,
                    "is_today": (d == today),
                    "is_sat": is_sat,
                    "is_sun": is_sun,
                    "is_holiday": is_holiday,
                    "holidays": feriados if in_month else [],
                    "leave_type": leave_type,
                })

            semanas.append({"days": dias})

        while len(semanas) < 6:
            semanas.append(_blank_week())

        semanas = semanas[:6]

        meses.append({
            "month": mes,
            "name": MESES_PT[mes],
            "weeks": semanas,
        })

    return {
        "year": ano,
        "weekdays": DIAS_SEMANA_PT,
        "months": meses,
    }


def _dias_efetivos_licenca(l):
    if getattr(l, "numero_dias", None):
        return int(l.numero_dias)

    obs = getattr(getattr(l, "artigo", None), "observacoes", "") or ""
    cont = bool(getattr(l, "continuacao_licenca", False))

    if obs == "Artigo referidos a toque de ordem do dia útil anterior" and not cont:
        return int(getattr(l, "dias_uteis_comeca_dia_anterior", 0) or 0)

    if obs == "Artigo referidos a toque de ordem do dia útil anterior" and cont:
        return int(getattr(l, "dias_uteis_comeca_proprio_dia", 0) or 0)

    if obs == "Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)" and not cont:
        return int(getattr(l, "dias_uteis_comeca_proprio_dia", 0) or 0)

    return 0


def _sum_dias(qs):
    total = 0
    for l in qs:
        total += _dias_efetivos_licenca(l)
    return total


def _ferias_urls(licenca, is_militar: bool):
    codigo = getattr(getattr(licenca, "artigo", None), "codigo_artigo", "")
    print_url = f"/gestao/area_individual/gestao/ferias/passaporte/{licenca.id}/imprimir/"

    if is_militar:
        if codigo == "FAAM":
            base = f"/gestao/area_individual/gestao/ferias/ano_anterior/{licenca.id}/"
            return base + "editar/", base + "apagar/", print_url
        if codigo == "FACM":
            base = f"/gestao/area_individual/gestao/ferias/ano_corrente/{licenca.id}/"
            return base + "editar/", base + "apagar/", print_url
        if codigo == "FTSM":
            base = f"/gestao/area_individual/gestao/ferias/tempo_servico/{licenca.id}/"
            return base + "editar/", base + "apagar/", print_url
        if codigo in ("FRVM", "ACTM"):
            base = f"/gestao/area_individual/gestao/ferias/outros/{licenca.id}/"
            return base + "editar/", base + "apagar/", print_url
    else:
        if codigo == "FAAC":
            base = f"/gestao/area_individual/gestao/ferias/ano_anterior/civis/{licenca.id}/"
            return base + "editar/", base + "apagar/", print_url
        if codigo == "FACC":
            base = f"/gestao/area_individual/gestao/ferias/ano_corrente/civis/{licenca.id}/"
            return base + "editar/", base + "apagar/", print_url
        if codigo == "FTSC":
            base = f"/gestao/area_individual/gestao/ferias/tempo_servico/civis/{licenca.id}/"
            return base + "editar/", base + "apagar/", print_url

    return None, None, print_url


def _iter_dias_marcados_ferias(licenca):
    """
    Regras:
    - Marca só dias entre inicio e fim (intervalo), mas:
      - se começar entre 12:00 e 23:59, não marca o 1º dia
      - nunca marca o último dia
    - devolve um set() de dates para marcar
    """
    if not getattr(licenca, "data_hora_inicio", None) or not getattr(licenca, "data_hora_fim", None):
        return set()

    inicio_dt = licenca.data_hora_inicio
    fim_dt = licenca.data_hora_fim

    inicio_d = inicio_dt.date()
    fim_d = fim_dt.date()

    # se começar >= 12:00, pula o 1º dia
    if inicio_dt.time() >= time(12, 0):
        inicio_d = inicio_d + timedelta(days=1)

    # nunca marca o último dia
    fim_d = fim_d - timedelta(days=1)

    if inicio_d > fim_d:
        return set()

    dias = set()
    d = inicio_d
    while d <= fim_d:
        dias.add(d)
        d += timedelta(days=1)

    return dias


def _build_leave_map(licencas_qs):
    """
    Devolve dict: { date: "faam"|"ftsm"|"facm"|"fout" }
    Se houver sobreposição, mantém o primeiro que aparecer.
    """
    C_FAAM = ("FAAM", "FAAC")
    C_FACM = ("FACM", "FACC")
    C_FTSM = ("FTSM", "FTSC")
    C_FOUT = ("FRVM", "ACTM")

    leave_map = {}

    for l in licencas_qs:
        codigo = getattr(getattr(l, "artigo", None), "codigo_artigo", "") or ""

        if codigo in C_FAAM:
            tipo = "faam"
        elif codigo in C_FTSM:
            tipo = "ftsm"
        elif codigo in C_FACM:
            tipo = "facm"
        elif codigo in C_FOUT:
            tipo = "fout"
        else:
            continue

        for d in _iter_dias_marcados_ferias(l):
            leave_map.setdefault(d, tipo)

    return leave_map


def _calendario_com_licencas(user_id: int, ano: int, feriados_qs):
    """
    Devolve calendario_ano já com leave_map (leave_type em cada dia),
    para o template pintar as férias por tipo.
    """
    inicio_ano = timezone.make_aware(datetime(ano, 1, 1, 0, 0, 0))
    fim_ano = timezone.make_aware(datetime(ano, 12, 31, 23, 59, 59))

    licencas_para_cal = (
        PessoaVinculadaSituacaoDiariaIndividual.objects
        .filter(
            user_id=user_id,
            artigo__codigo_artigo__in=CODIGOS_TODOS,
            anulado=False,
            data_hora_inicio__lte=fim_ano,
            data_hora_fim__gte=inicio_ano,
        )
        .select_related("artigo")
        .order_by("data_hora_inicio", "id")
    )

    leave_map = _build_leave_map(licencas_para_cal)
    return _build_year_calendar(ano, feriados_qs, leave_map=leave_map)


C_FAAM = ("FAAM", "FAAC")
C_FACM = ("FACM", "FACC")
C_FTSM = ("FTSM", "FTSC")
C_FOUT = ("FRVM", "ACTM")
CODIGOS_TODOS = (C_FAAM + C_FACM + C_FTSM + C_FOUT)


def ferias_base_qs(user_id: int, ano: int):
    inicio_ano = timezone.make_aware(datetime(ano, 1, 1, 0, 0, 0))
    fim_ano = timezone.make_aware(datetime(ano, 12, 31, 23, 59, 59))

    return (
        PessoaVinculadaSituacaoDiariaIndividual.objects
        .filter(
            user_id=user_id,
            artigo__codigo_artigo__in=CODIGOS_TODOS,
            data_hora_inicio__lte=fim_ano,
            data_hora_fim__gte=inicio_ano,
        )
        .select_related("artigo")
    )


def build_stats_ferias(dias_de_ferias_qs, base_qs, agora):
    direitos = {"faam_total": 0, "facm_total": 0, "ftsm_total": 0, "fout_total": 0}
    if dias_de_ferias_qs.exists():
        d = dias_de_ferias_qs.first()
        direitos["faam_total"] = int(getattr(d, "dias_ferias_ano_anterior", 0) or 0)
        direitos["facm_total"] = int(getattr(d, "dias_ferias_ano_corrente", 0) or 0)
        direitos["ftsm_total"] = int(getattr(d, "dias_ferias_tempo_servico", 0) or 0)
        direitos["fout_total"] = int(getattr(d, "dias_ferias_outros", 0) or 0)

    faam = base_qs.filter(artigo__codigo_artigo__in=C_FAAM, anulado=False)
    facm = base_qs.filter(artigo__codigo_artigo__in=C_FACM, anulado=False)
    ftsm = base_qs.filter(artigo__codigo_artigo__in=C_FTSM, anulado=False)
    fout = base_qs.filter(artigo__codigo_artigo__in=C_FOUT, anulado=False)

    faam_gozadas = faam.filter(data_hora_fim__lte=agora, verificacao=True)
    facm_gozadas = facm.filter(data_hora_fim__lte=agora, verificacao=True)
    ftsm_gozadas = ftsm.filter(data_hora_fim__lte=agora, verificacao=True)
    fout_gozadas = fout.filter(data_hora_fim__lte=agora, verificacao=True)

    faam_planeadas = _sum_dias(faam)
    facm_planeadas = _sum_dias(facm)
    ftsm_planeadas = _sum_dias(ftsm)
    fout_planeadas = _sum_dias(fout)

    faam_goz = _sum_dias(faam_gozadas)
    facm_goz = _sum_dias(facm_gozadas)
    ftsm_goz = _sum_dias(ftsm_gozadas)
    fout_goz = _sum_dias(fout_gozadas)

    return {
        "faam": {
            "total": direitos["faam_total"],
            "planeadas": faam_planeadas,
            "gozadas": faam_goz,
            "por_planear": max(direitos["faam_total"] - faam_planeadas, 0),
            "overplanned": (faam_planeadas > direitos["faam_total"]),
        },
        "facm": {
            "total": direitos["facm_total"],
            "planeadas": facm_planeadas,
            "gozadas": facm_goz,
            "por_planear": max(direitos["facm_total"] - facm_planeadas, 0),
            "overplanned": (facm_planeadas > direitos["facm_total"]),
        },
        "ftsm": {
            "total": direitos["ftsm_total"],
            "planeadas": ftsm_planeadas,
            "gozadas": ftsm_goz,
            "por_planear": max(direitos["ftsm_total"] - ftsm_planeadas, 0),
            "overplanned": (ftsm_planeadas > direitos["ftsm_total"]),
        },
        "fout": {
            "total": direitos["fout_total"],
            "planeadas": fout_planeadas,
            "gozadas": fout_goz,
            "por_planear": max(direitos["fout_total"] - fout_planeadas, 0),
            "overplanned": (fout_planeadas > direitos["fout_total"]),
        },
    }


def construir_contexto_carreira_jd(pk):
    hoje = timezone.now().date()

    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)

    # ===============================
    # LOUVORES (1 query)
    # ===============================
    louvores = list(
        PessoaVinculadaCarreiraJDLouvores.objects
        .filter(user_id=pk)
        .select_related("entidade")
        .order_by("-data")
    )

    nr_louvores = len(louvores)
    louvor_recente = louvores[0] if louvores else None

    # ===============================
    # CONDECORAÇÕES (1 query)
    # ===============================
    condecoracoes = list(
        PessoaVinculadaCarreiraJDCondecoracoes.objects
        .filter(user_id=pk)
        .select_related("condecoracao")
        .prefetch_related("louvores_cativos")
        .order_by("-data")
    )

    nr_condecoracoes = len(condecoracoes)
    condecoracao_recente = condecoracoes[0] if condecoracoes else None

    # ===============================
    # FUNÇÃO DURAÇÃO
    # ===============================
    def calc(data):
        if not data:
            return 0, 0, 0, 0

        total = (hoje - data).days
        anos = total // 365
        meses = (total % 365) // 30
        dias = (total % 365) % 30
        return total, anos, meses, dias

    l_total, l_anos, l_meses, l_dias = calc(louvor_recente.data if louvor_recente else None)
    c_total, c_anos, c_meses, c_dias = calc(condecoracao_recente.data if condecoracao_recente else None)

    # ===============================
    # LOUVORES CATIVOS
    # ===============================
    louvores_cativos_ids = list({
        l.id
        for c in condecoracoes
        for l in c.louvores_cativos.all()
    })

    # ===============================
    # CLASSIFICAÇÃO (em memória)
    # ===============================
    def contem(texto, termos):
        texto = (texto or "").lower()
        return any(t.lower() in texto for t in termos)

    grupos = {
        "louvor_msd_p1": [],
        "louvor_msd_p2": [],
        "louvor_msd_p3": [],

        "louvor_mmm_p1": [],
        "louvor_mmm_p2": [],
        "louvor_mmm_p3": [],
        "louvor_mmm_p4": [],
        "louvor_mmm_p5": [],
        "louvor_mmm_p6": [],
        "louvor_mmm_p7": [],

        "louvor_mah_p1": [],
        "louvor_mah_p2": [],
        "louvor_mah_p3": [],
        "louvor_mah_p4": [],
    }

    for l in louvores:
        t = l.texto or ""

        if contem(t, ["Relevantes"]):
            grupos["louvor_msd_p1"].append(l)

        if contem(t, ["Extraordinários", "Extraordinarios"]):
            grupos["louvor_msd_p2"].append(l)

        if contem(t, ["Honra e lustre"]):
            grupos["louvor_msd_p3"].append(l)

        if contem(t, ["Excecionais qualidades e virtudes militares"]):
            grupos["louvor_mmm_p1"].append(l)

        if contem(t, ["Elevados dotes de carácter", "caracter"]):
            grupos["louvor_mmm_p2"].append(l)

        if contem(t, ["Lealdade"]):
            grupos["louvor_mmm_p3"].append(l)

        if contem(t, ["Abnega"]):
            grupos["louvor_mmm_p4"].append(l)

        if contem(t, ["Espírito de sacrifício", "sacrificio"]):
            grupos["louvor_mmm_p5"].append(l)

        if contem(t, ["Obediência", "Obediencia"]):
            grupos["louvor_mmm_p6"].append(l)

        if contem(t, ["Competência Profissional"]):
            grupos["louvor_mmm_p7"].append(l)

        if contem(t, ["Elevada competência"]):
            grupos["louvor_mah_p1"].append(l)

        if contem(t, ["Extraordinário desempenho"]):
            grupos["louvor_mah_p2"].append(l)

        if contem(t, ["Relevantes qualidades pessoais"]):
            grupos["louvor_mah_p3"].append(l)

        if contem(t, ["Contribuindo significativamente"]) and contem(t, ["Exército", "Exercito"]):
            grupos["louvor_mah_p4"].append(l)

    return {
        **grupos,

        "user": user,
        "pessoa_vinculada": pessoa_vinculada,

        "carreira_jd_louvores": louvores,
        "nr_carreira_jd_louvores": nr_louvores,
        "carreira_jd_louvores_recente": louvor_recente,
        "l_dias_diferenca": l_total,
        "l_total_dias": l_total,
        "l_anos": l_anos,
        "l_meses": l_meses,
        "l_dias": l_dias,

        "carreira_jd_condecoracoes": condecoracoes,
        "nr_carreira_jd_condecoracoes": nr_condecoracoes,
        "carreira_jd_condecoracoes_recente": condecoracao_recente,
        "c_dias_diferenca": c_total,
        "c_total_dias": c_total,
        "c_anos": c_anos,
        "c_meses": c_meses,
        "c_dias": c_dias,

        "condecoracoes": condecoracoes,
        "louvores_cativos_ids": louvores_cativos_ids,
    }
