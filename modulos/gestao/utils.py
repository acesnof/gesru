from datetime import datetime
from modulos.pessoas.vinculadas.models import SinopsesManuais, GuiasMarchaInternasSinopses, GuiasMarchaExternasSinopses
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User


def get_dashboard_prefixo(
        subun_ccs=False,
        subun_compge=False,
        subun_btm=False,
        subun_btm_ccs=False,
        subun_btm_ctm=False,
        subun_btm_ctmap=False,
        em_secpes_pessoal=False,
):
    if subun_ccs:
        return "/gestao/ccs/secretaria"

    if subun_compge:
        return "/gestao/compge/secretaria"

    if subun_btm:
        return "/gestao/btm/secretaria"

    if subun_btm_ccs:
        return "/gestao/btm/ccs/secretaria"

    if subun_btm_ctm:
        return "/gestao/btm/ctm/secretaria"

    if subun_btm_ctmap:
        return "/gestao/btm/ctmap/secretaria"

    if em_secpes_pessoal:
        return "/gestao/em/secpes/pessoal"

    return ""


def obter_ultimo_numero_sinopse():
    ano_atual = datetime.now().year

    # Comparar a parte sequencial como inteiro, incluindo números acima de 99.
    ultimo_numero_geral = 0
    for model in (SinopsesManuais, GuiasMarchaInternasSinopses, GuiasMarchaExternasSinopses):
        numeros = model.objects.filter(data__year=ano_atual).values_list('numero', flat=True)
        for numero in numeros:
            try:
                sequencial = int(str(numero or '').split('/', 1)[0].strip())
            except ValueError:
                continue
            ultimo_numero_geral = max(ultimo_numero_geral, sequencial)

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


def pode_alterar_ferias(area, estado_marcacao_ferias, user):
    """
    Mostra os botões Adicionar/Editar/Apagar das licenças para férias.

    SecPes: sempre. Restantes secretarias: nunca com a marcação de férias
    fechada (estado True); caso contrário, se for praça ou com a marcação aberta.
    """
    if area == "em_secpes":
        return True
    estado = getattr(estado_marcacao_ferias, "estado", None)
    if estado is True:
        return False
    identificacao = getattr(user, "pessoa_vinculada_identificacao", None)
    categoria = getattr(getattr(identificacao, "categoria_militar", None), "extenso", None)
    return categoria == "Praça" or estado is False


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


import json
import re
import unicodedata

CORES_ANALISE_JD = {
    "msd": "#C62817",
    "mmm": "#963B44",
    "mcsj": "#5274d8",
    "mah": "#354B8B",
}

FRASES_ANALISE_JD = {
    "msd_p1": {"medalha": "msd", "texto": "Relevantes", "frases": ["Relevantes"]},
    "msd_p2": {"medalha": "msd", "texto": "Extraordinários", "frases": ["Extraordinários", "Extraordinarios"]},
    "msd_p3": {"medalha": "msd", "texto": "Honra e lustre", "frases": ["Honra e lustre"]},

    "mmm_p1": {
        "medalha": "mmm",
        "texto": "Excecionais qualidades e virtudes militares",
        "frases": [
            "Excecionais qualidades e virtudes militares",
            "Excepcionais qualidades e virtudes militares",
            "Excecionais qualidades pessoais e virtudes militares",
            "Excepcionais qualidades pessoais e virtudes militares",
        ],
    },
    "mmm_p2": {
        "medalha": "mmm",
        "texto": "Elevados dotes de carácter",
        "frases": [
            "Elevados dotes de carácter",
            "Elevados dotes de caráter",
        ],
    },
    "mmm_p3": {"medalha": "mmm", "texto": "Lealdade", "frases": ["Lealdade"]},
    "mmm_p4": {"medalha": "mmm", "texto": "Abnegação", "frases": ["Abnegação"]},
    "mmm_p5": {"medalha": "mmm", "texto": "Espírito de sacrifício", "frases": ["Espírito de sacrifício"]},
    "mmm_p6": {"medalha": "mmm", "texto": "Obediência", "frases": ["Obediência", "Obediencia"]},
    "mmm_p7": {"medalha": "mmm", "texto": "Competência profissional", "frases": ["Competência profissional"]},

    "mcsj_p1": {"medalha": "mcsj", "texto": "Elevada competência", "frases": ["Elevada competência"]},
    "mcsj_p2": {
        "medalha": "mcsj",
        "texto": "Âmbito técnico-profissional",
        "frases": ["Âmbito técnico-profissional", "técnico-profissional"],
    },
    "mcsj_p3": {"medalha": "mcsj", "texto": "Extraordinário desempenho", "frases": ["Extraordinário desempenho"]},
    "mcsj_p4": {"medalha": "mcsj", "texto": "Relevantes qualidades pessoais", "frases": ["Relevantes qualidades pessoais"]},
    "mcsj_p5": {
        "medalha": "mcsj",
        "texto": "Contribuindo significativamente para a eficiência, prestígio e cumprimento da missão do Estado-Maior-General das Forças Armadas",
        "frases": [],
    },

    "mah_p1": {"medalha": "mah", "texto": "Elevada competência", "frases": ["Elevada competência"]},
    "mah_p2": {
        "medalha": "mah",
        "texto": "Âmbito técnico-profissional",
        "frases": ["Âmbito técnico-profissional", "técnico-profissional"],
    },
    "mah_p3": {"medalha": "mah", "texto": "Extraordinário desempenho", "frases": ["Extraordinário desempenho"]},
    "mah_p4": {"medalha": "mah", "texto": "Relevantes qualidades pessoais", "frases": ["Relevantes qualidades pessoais"]},
    "mah_p5": {
        "medalha": "mah",
        "texto": "Contribuindo significativamente para a eficiência, prestígio e cumprimento da missão do Exército",
        "frases": [],
    },
}

PADROES_ESPECIAIS_MISSAO_JD = {
    "mah_p5": {
        "inicio": (
            r"contribu(?:indo|ido)"
            r".{0,120}?"
            r"significativamente"
            r".{0,120}?"
            r"eficiencia"
            r".{0,120}?"
            r"prestigio"
            r".{0,120}?"
            r"cumprimento\s+da\s+missao"
        ),
        "fim": r"\bexercito\b",
    },

    "mcsj_p5": {
        "inicio": (
            r"contribu(?:indo|ido)"
            r".{0,120}?"
            r"significativamente"
            r".{0,120}?"
            r"eficiencia"
            r".{0,120}?"
            r"prestigio"
            r".{0,120}?"
            r"cumprimento\s+da\s+missao"
        ),
        "fim": (
            r"\bestado[-\s]*maior[-\s]*general\s+das\s+forcas\s+armadas\b"
        ),
    },
}


def normalizar_texto_jd(texto):
    texto = texto or ""
    texto = texto.lower()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return texto


def mapa_normalizado_para_real_jd(texto):
    mapa = []
    normalizado = []

    for indice_real, caractere in enumerate(texto or ""):
        caractere_norm = unicodedata.normalize("NFD", caractere.lower())
        caractere_norm = "".join(c for c in caractere_norm if unicodedata.category(c) != "Mn")

        for c in caractere_norm:
            normalizado.append(c)
            mapa.append(indice_real)

    return "".join(normalizado), mapa


def adicionar_ranges_jd(texto_original, termo_original):
    texto_norm, mapa = mapa_normalizado_para_real_jd(texto_original)
    termo_norm = normalizar_texto_jd(termo_original)

    ranges = []

    if not termo_norm:
        return ranges

    for match in re.finditer(re.escape(termo_norm), texto_norm):
        inicio_norm = match.start()
        fim_norm = match.end()

        try:
            inicio_real = mapa[inicio_norm]
            fim_real = mapa[fim_norm - 1] + 1
        except IndexError:
            continue

        ranges.append({
            "start": inicio_real,
            "end": fim_real,
            "text": texto_original[inicio_real:fim_real],
        })

    return ranges


def adicionar_ranges_regex_normalizado_jd(texto_original, padrao_norm):
    texto_norm, mapa = mapa_normalizado_para_real_jd(texto_original)
    ranges = []

    for match in re.finditer(padrao_norm, texto_norm):
        inicio_norm = match.start()
        fim_norm = match.end()

        try:
            inicio_real = mapa[inicio_norm]
            fim_real = mapa[fim_norm - 1] + 1
        except IndexError:
            continue

        ranges.append({
            "start": inicio_real,
            "end": fim_real,
            "text": texto_original[inicio_real:fim_real],
        })

    return ranges


def adicionar_ranges_missao_duas_partes_jd(texto_original, padrao_inicio, padrao_fim):
    texto_norm, mapa = mapa_normalizado_para_real_jd(texto_original)

    ranges = []

    match_inicio = re.search(
        padrao_inicio,
        texto_norm,
        re.IGNORECASE | re.DOTALL
    )

    if not match_inicio:
        return ranges

    texto_depois_inicio = texto_norm[match_inicio.end():]
    match_fim = re.search(
        padrao_fim,
        texto_depois_inicio,
        re.IGNORECASE | re.DOTALL
    )

    if not match_fim:
        return ranges

    inicio_fim_norm = match_inicio.end() + match_fim.start()
    fim_fim_norm = match_inicio.end() + match_fim.end()

    try:
        inicio1_real = mapa[match_inicio.start()]
        fim1_real = mapa[match_inicio.end() - 1] + 1

        inicio2_real = mapa[inicio_fim_norm]
        fim2_real = mapa[fim_fim_norm - 1] + 1
    except IndexError:
        return []

    ranges.append({
        "start": inicio1_real,
        "end": fim1_real,
        "text": texto_original[inicio1_real:fim1_real],
    })

    ranges.append({
        "start": inicio2_real,
        "end": fim2_real,
        "text": texto_original[inicio2_real:fim2_real],
    })

    return ranges


def _ranges_sem_sobreposicao_jd(ranges):
    ranges_ordenados = sorted(
        ranges,
        key=lambda r: ((r["end"] - r["start"]), -r["start"]),
        reverse=True
    )

    finais = []

    for r in ranges_ordenados:
        sobrepoe = False

        for existente in finais:
            if r["start"] < existente["end"] and r["end"] > existente["start"]:
                sobrepoe = True
                break

        if not sobrepoe:
            finais.append(r)

    return sorted(finais, key=lambda r: r["start"])


def analisar_texto_louvor_jd(texto):
    texto = texto or ""

    resultado = {}
    ranges_gerais = []

    for chave, config in FRASES_ANALISE_JD.items():
        medalha = config["medalha"]
        cor = CORES_ANALISE_JD[medalha]

        item = {
            "encontrado": False,
            "medalha": medalha,
            "cor": cor,
            "texto": config["texto"],
            "ranges": [],
        }

        if chave in ["mah_p2", "mcsj_p2"]:
            padroes_tecnico_profissional = [
                r"ambito\s+tecnico\s*[-\s]*\s*profissional",
                r"tecnico\s*[-\s]*\s*profissional",
            ]

            for padrao in padroes_tecnico_profissional:
                ranges = adicionar_ranges_regex_normalizado_jd(texto, padrao)

                if ranges:
                    item["encontrado"] = True
                    item["ranges"].extend(ranges)
                    break


        elif chave in PADROES_ESPECIAIS_MISSAO_JD:

            regra = PADROES_ESPECIAIS_MISSAO_JD[chave]

            ranges = adicionar_ranges_missao_duas_partes_jd(

                texto,

                regra["inicio"],

                regra["fim"]

            )

            if ranges:
                item["encontrado"] = True

                item["ranges"].extend(ranges)

        else:
            for frase in config["frases"]:
                ranges = adicionar_ranges_jd(texto, frase)

                if ranges:
                    item["encontrado"] = True
                    item["ranges"].extend(ranges)
                    break

        resultado[chave] = item

        for r in item["ranges"]:
            ranges_gerais.append({
                "start": r["start"],
                "end": r["end"],
                "classe": f"highlight_{medalha}",
                "medalha": medalha,
                "texto": r["text"],
            })

    criterios_por_medalha = {}
    for item in resultado.values():
        criterios_por_medalha.setdefault(item["medalha"], []).append(item["encontrado"])
    resultado["_ranges"] = _ranges_sem_sobreposicao_jd(ranges_gerais)
    resultado["medalhas_elegiveis"] = [
        medalha for medalha, criterios in criterios_por_medalha.items() if all(criterios)
    ]

    return resultado


def construir_contexto_carreira_jd(pk):
    hoje = timezone.now().date()

    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)

    louvores = list(
        PessoaVinculadaCarreiraJDLouvores.objects
        .filter(user_id=pk)
        .select_related("entidade")
        .order_by("-data")
    )

    nr_louvores = len(louvores)
    louvor_recente = louvores[0] if louvores else None

    condecoracoes = list(
        PessoaVinculadaCarreiraJDCondecoracoes.objects
        .filter(user_id=pk)
        .select_related("condecoracao")
        .prefetch_related("louvores_cativos")
        .order_by("-data")
    )

    nr_condecoracoes = len(condecoracoes)
    condecoracao_recente = condecoracoes[0] if condecoracoes else None

    def calc(data):
        if not data:
            return 0, 0, 0, 0

        total = (hoje - data).days
        anos = total // 365
        meses = (total % 365) // 30
        dias = (total % 365) % 30

        return total, anos, meses, dias

    l_total, l_anos, l_meses, l_dias = calc(
        louvor_recente.data if louvor_recente else None
    )

    c_total, c_anos, c_meses, c_dias = calc(
        condecoracao_recente.data if condecoracao_recente else None
    )

    louvores_cativos_ids = list({
        louvor.id
        for condecoracao in condecoracoes
        for louvor in condecoracao.louvores_cativos.all()
    })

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

        "louvor_mcsj_p1": [],
        "louvor_mcsj_p2": [],
        "louvor_mcsj_p3": [],
        "louvor_mcsj_p4": [],
        "louvor_mcsj_p5": [],

        "louvor_mah_p1": [],
        "louvor_mah_p2": [],
        "louvor_mah_p3": [],
        "louvor_mah_p4": [],
        "louvor_mah_p5": [],
    }

    for louvor in louvores:
        analise = analisar_texto_louvor_jd(louvor.texto)

        louvor.analise_jd = analise
        louvor.analise_jd_json = json.dumps(
            analise.get("_ranges", []),
            ensure_ascii=False
        )

        for chave in grupos.keys():
            chave_sem_prefixo = chave.replace("louvor_", "")

            if analise.get(chave_sem_prefixo, {}).get("encontrado"):
                grupos[chave].append(louvor)

    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,

        "carreira_jd_louvores": louvores,
        "carreira_jd_louvores_recente": louvor_recente if louvor_recente else 0,
        "nr_carreira_jd_louvores": nr_louvores,

        "carreira_jd_condecoracoes": condecoracoes,
        "carreira_jd_condecoracoes_recente": condecoracao_recente if condecoracao_recente else 0,
        "nr_carreira_jd_condecoracoes": nr_condecoracoes,

        "louvores_cativos_ids": louvores_cativos_ids,

        "l_total": l_total,
        "l_anos": l_anos,
        "l_meses": l_meses,
        "l_dias": l_dias,

        "c_total": c_total,
        "c_anos": c_anos,
        "c_meses": c_meses,
        "c_dias": c_dias,
    }

    context.update(grupos)

    return context


# =============================================================================
# PAUTA DE CHAMADA - UTILITÁRIOS COMUNS
# =============================================================================

from datetime import datetime, time, timedelta
import unicodedata

from django.db.models import Q
from django.utils import timezone
from django.utils.timezone import localtime

from modulos.gestao.models import (
    User,
    FeriadosGlobal,
    PessoaVinculadaImpedimentoFuncaoCargo,
    PessoaVinculadaSituacaoDiariaIndividual,
)

TIPOS_PAUTA_VALIDOS = ["pracas", "graduados", "todos"]

NOMES_DIAS_SEMANA_PAUTA = [
    {"nome": "Segunda-feira", "abreviado": "Seg"},
    {"nome": "Terça-feira", "abreviado": "Ter"},
    {"nome": "Quarta-feira", "abreviado": "Qua"},
    {"nome": "Quinta-feira", "abreviado": "Qui"},
    {"nome": "Sexta-feira", "abreviado": "Sex"},
]

LEGENDA_BASE_PAUTA = [
    {"abreviatura": "LIC", "situacao": "Licença"},
    {"abreviatura": "DIS", "situacao": "Dispensa"},
    {"abreviatura": "DIL", "situacao": "Diligência"},
    {"abreviatura": "CVL", "situacao": "Convalescença"},
    {"abreviatura": "SVÇ", "situacao": "Serviço"},
    {"abreviatura": "C/E", "situacao": "Curso/Estágio"},
    {"abreviatura": "CIT", "situacao": "Certificado de Incapacidade Temporária"},
    {"abreviatura": "FND", "situacao": "Força Nacional Destacada"},
    {"abreviatura": "JHI", "situacao": "Junta Hospitalar de Inspeção"},
    {"abreviatura": "GM", "situacao": "Guia de Marcha"},
    {"abreviatura": "CON", "situacao": "Consulta"},
    {"abreviatura": "AUS", "situacao": "Ausente"},
    {"abreviatura": "BH", "situacao": "Baixa Hospitalar"},
    {"abreviatura": "P/D", "situacao": "Preso/Detido"},
]


def pauta_chamada_segunda_feira_da_semana(data_base):
    """
    Recebe uma data e devolve a segunda-feira dessa semana.

    Exemplo:
        quarta-feira 26/06/2026 -> segunda-feira 22/06/2026
    """
    return data_base - timedelta(days=data_base.weekday())


def pauta_chamada_parse_semana_get(valor):
    """
    Lê o parâmetro GET ?semana=YYYY-MM-DD.

    Se vier vazio ou inválido, devolve a segunda-feira da semana atual.
    """
    hoje = timezone.localdate()

    if not valor:
        return pauta_chamada_segunda_feira_da_semana(hoje)

    try:
        data_recebida = datetime.strptime(valor, "%Y-%m-%d").date()
        return pauta_chamada_segunda_feira_da_semana(data_recebida)
    except (TypeError, ValueError):
        return pauta_chamada_segunda_feira_da_semana(hoje)


def pauta_chamada_get_feriados_da_semana(data_inicio_semana, data_fim_semana):
    """
    Devolve os feriados existentes entre segunda e sexta-feira.

    Estrutura devolvida:
        {
            date(2026, 6, 24): "São João",
        }

    Isto permite ao template pintar a coluna inteira do feriado.
    """
    feriados = (
        FeriadosGlobal.objects
        .filter(data__gte=data_inicio_semana, data__lte=data_fim_semana)
        .values("data", "descricao")
    )

    return {
        feriado["data"]: feriado.get("descricao") or "Feriado"
        for feriado in feriados
    }


def pauta_chamada_normalizar_texto(valor):
    """
    Normaliza texto para comparações:
      - remove espaços laterais;
      - passa para maiúsculas;
      - remove acentuação.

    Assim, SVÇ e SVC são tratados da mesma forma.
    """
    valor = (valor or "").strip().upper()
    valor = unicodedata.normalize("NFKD", valor)
    return "".join(c for c in valor if not unicodedata.combining(c))


def pauta_chamada_eh_servico(abreviatura):
    """
    Serviço é identificado por SVÇ/SVC.
    """
    return pauta_chamada_normalizar_texto(abreviatura) == "SVC"


def pauta_chamada_intervalos_periodo_do_dia(dia):
    """
    Define os períodos da pauta.

    Manhã:
        08h30 até 14h30

    Tarde:
        14h30 até 00h00 do dia seguinte
    """
    tz = timezone.get_current_timezone()

    inicio_manha = timezone.make_aware(datetime.combine(dia, time(8, 30)), tz)
    fim_manha = timezone.make_aware(datetime.combine(dia, time(14, 30)), tz)

    inicio_tarde = timezone.make_aware(datetime.combine(dia, time(14, 30)), tz)
    fim_tarde = timezone.make_aware(datetime.combine(dia + timedelta(days=1), time(0, 0)), tz)

    return {
        "manha": (inicio_manha, fim_manha),
        "tarde": (inicio_tarde, fim_tarde),
    }


def pauta_chamada_situacao_sobrepoe_periodo(situacao, dia, inicio_periodo, fim_periodo):
    """
    Verifica se uma situação deve aparecer numa célula M/T.

    Regra especial do SVÇ:
      - só aparece no dia de início;
      - marca manhã e tarde desse dia;
      - não passa para os dias seguintes.

    Restantes situações:
      - aparecem por sobreposição de intervalo.
    """
    if not situacao or not situacao.data_hora_inicio or not situacao.data_hora_fim:
        return False

    abreviatura = getattr(situacao.situacao_diaria, "abreviatura", "") or ""

    inicio_situacao = localtime(situacao.data_hora_inicio)
    fim_situacao = localtime(situacao.data_hora_fim)

    if pauta_chamada_eh_servico(abreviatura):
        return inicio_situacao.date() == dia

    return inicio_situacao < fim_periodo and fim_situacao > inicio_periodo


def pauta_chamada_classe_cor_situacao(abreviatura):
    """
    Define a classe CSS da célula.

    SVÇ:
        pauta-celula-servico

    Todas as outras situações, incluindo CON:
        pauta-celula-situacao
    """
    if pauta_chamada_eh_servico(abreviatura):
        return "pauta-celula-servico"

    return "pauta-celula-situacao"


def pauta_chamada_texto_funcao_dependencia(impedimento):
    """
    Monta o texto do impedimento/função/cargo.

    Exemplo:
        Arrecadação Material de Guerra - CCS
    """
    if not impedimento or not impedimento.funcao:
        return ""

    nome_funcao = getattr(impedimento.funcao, "nome", "") or str(impedimento.funcao)
    dependencia = getattr(getattr(impedimento.funcao, "dependencia", None), "nome", "") or ""

    if dependencia:
        return f"{nome_funcao} - {dependencia}"

    return nome_funcao


def pauta_chamada_get_impedimentos_por_user(user_ids):
    """
    Devolve um dicionário com os impedimentos por user.

    Estrutura:
        {
            10: "Arrecadação Material de Guerra - CCS; Parque Auto - CCS",
            11: "",
        }
    """
    impedimentos_por_user = {user_id: "" for user_id in user_ids}

    impedimentos = (
        PessoaVinculadaImpedimentoFuncaoCargo.objects
        .filter(user_id__in=user_ids, funcao__isnull=False)
        .select_related("funcao", "funcao__dependencia")
        .order_by("user_id", "funcao__ordem", "funcao__nome")
    )

    temp = {}

    for impedimento in impedimentos:
        texto = pauta_chamada_texto_funcao_dependencia(impedimento)

        if not texto:
            continue

        temp.setdefault(impedimento.user_id, []).append(texto)

    for user_id, lista in temp.items():
        impedimentos_por_user[user_id] = "; ".join(lista)

    return impedimentos_por_user


def pauta_chamada_get_pessoas_base(
        tipo,
        data_inicio_semana,
        data_fim_semana,
        subunidade,
        unidade,
):
    """
    Devolve as pessoas que entram na pauta.

    tipo:
        pracas:
            apenas categoria militar Praça

        graduados:
            Oficiais e Sargentos

        todos:
            todas as pessoas ativas da subunidade, incluindo civis

    Regras:
        - unidade indicada;
        - subunidade indicada;
        - situação atual Ativo;
        - não conta administrativa;
        - não em formação, de acordo com
          PessoaVinculadaIdentificacao.em_formacao.
    """
    filtros = (
            Q(pessoa_vinculada__conta_administrativa=False) &
            Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso=unidade) &
            Q(pessoa_vinculada_colocacao__subunidade__abreviatura=subunidade) &
            Q(pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            (
                    Q(pessoa_vinculada_identificacao__em_formacao=False) |
                    Q(pessoa_vinculada_identificacao__em_formacao__isnull=True)
            )
    )

    if tipo == "pracas":
        filtros &= Q(pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")

    elif tipo == "graduados":
        filtros &= Q(
            pessoa_vinculada_identificacao__categoria_militar__extenso__in=[
                "Oficial",
                "Sargento",
            ]
        )

    elif tipo == "todos":
        pass

    pessoas = (
        User.objects
        .filter(filtros)
        .select_related(
            "pessoa_vinculada",
            "pessoa_vinculada_identificacao",
            "pessoa_vinculada_identificacao__posto_categoria_civil",
            "pessoa_vinculada_identificacao__categoria_militar",
            "pessoa_vinculada_identificacao__situacao_atual",
            "pessoa_vinculada_colocacao",
            "pessoa_vinculada_colocacao__subunidade",
        )
        .order_by(
            "pessoa_vinculada_identificacao__posto_categoria_civil__ordem",
            "pessoa_vinculada_identificacao__codigo_antiguidade_relativa",
            "username",
        )
        .distinct()
    )

    return pessoas


def pauta_chamada_get_situacoes_por_user(user_ids, data_inicio_semana, data_fim_semana):
    """
    Vai buscar todas as situações que cruzam a semana selecionada.
    """
    tz = timezone.get_current_timezone()

    inicio_semana = timezone.make_aware(datetime.combine(data_inicio_semana, time(0, 0)), tz)
    fim_semana = timezone.make_aware(datetime.combine(data_fim_semana + timedelta(days=1), time(0, 0)), tz)

    situacoes = (
        PessoaVinculadaSituacaoDiariaIndividual.objects
        .filter(
            user_id__in=user_ids,
            data_hora_inicio__lt=fim_semana,
            data_hora_fim__gt=inicio_semana,
            anulado=False,
            transitar=False,
        )
        .select_related("user", "situacao_diaria")
        .order_by("user_id", "data_hora_inicio", "id")
    )

    situacoes_por_user = {user_id: [] for user_id in user_ids}

    for situacao in situacoes:
        situacoes_por_user.setdefault(situacao.user_id, []).append(situacao)

    return situacoes_por_user


def pauta_chamada_celula_periodo(situacoes_user, dia, inicio_periodo, fim_periodo):
    """
    Escolhe UMA e só UMA situação para cada célula M/T.

    Regra:
        - Nunca aparecem duas situações na mesma manhã ou tarde.
        - Se houver várias, fica a que começou primeiro.
    """
    situacoes_na_celula = []

    for situacao in situacoes_user:
        if not pauta_chamada_situacao_sobrepoe_periodo(
                situacao,
                dia,
                inicio_periodo,
                fim_periodo,
        ):
            continue

        abreviatura = getattr(situacao.situacao_diaria, "abreviatura", "") or ""
        abreviatura = abreviatura.strip()

        if not abreviatura:
            continue

        inicio_local = localtime(situacao.data_hora_inicio)
        fim_local = localtime(situacao.data_hora_fim)

        situacoes_na_celula.append({
            "abreviatura": abreviatura,
            "situacao": getattr(situacao.situacao_diaria, "situacao", "") or "",
            "inicio_dt": inicio_local,
            "fim_dt": fim_local,
            "inicio": inicio_local.strftime("%d/%m/%Y %H:%M"),
            "fim": fim_local.strftime("%d/%m/%Y %H:%M"),
            "classe": pauta_chamada_classe_cor_situacao(abreviatura),
        })

    if not situacoes_na_celula:
        return {
            "texto": "",
            "classe": "",
            "title": "",
        }

    situacoes_na_celula.sort(key=lambda item: item["inicio_dt"])
    item = situacoes_na_celula[0]

    return {
        "texto": item["abreviatura"],
        "classe": item["classe"],
        "title": f"{item['abreviatura']} - {item['situacao']} | De {item['inicio']} até {item['fim']}",
    }


def pauta_chamada_construir_linhas(
        pessoas,
        dias_semana,
        impedimentos_por_user,
        situacoes_por_user,
):
    """
    Constrói a lista final das linhas que o template vai desenhar.
    """
    linhas = []
    legenda_temp = {}

    for user in pessoas:
        pessoa_vinculada = getattr(user, "pessoa_vinculada", None)
        identificacao = getattr(pessoa_vinculada, "nim_posto_forma_arma_nome_abreviado", "") or ""

        if not identificacao:
            identificacao = getattr(pessoa_vinculada, "nim_posto_nome_apelido_em_uso", "") or str(user)

        situacoes_user = situacoes_por_user.get(user.id, [])
        dias = []

        for dia in dias_semana:
            intervalos = pauta_chamada_intervalos_periodo_do_dia(dia["data"])

            celula_manha = pauta_chamada_celula_periodo(
                situacoes_user,
                dia["data"],
                intervalos["manha"][0],
                intervalos["manha"][1],
            )

            celula_tarde = pauta_chamada_celula_periodo(
                situacoes_user,
                dia["data"],
                intervalos["tarde"][0],
                intervalos["tarde"][1],
            )

            for celula in [celula_manha, celula_tarde]:
                if not celula["texto"]:
                    continue

                for situacao in situacoes_user:
                    sit_abrev = getattr(situacao.situacao_diaria, "abreviatura", "") or ""

                    if sit_abrev.strip() == celula["texto"]:
                        legenda_temp[celula["texto"]] = getattr(
                            situacao.situacao_diaria,
                            "situacao",
                            "",
                        ) or ""
                        break

            dias.append({
                "data": dia["data"],
                "is_feriado": dia.get("is_feriado", False),
                "feriado_descricao": dia.get("feriado_descricao", ""),
                "manha": celula_manha,
                "tarde": celula_tarde,
            })

        linhas.append({
            "user_id": user.id,
            "identificacao": identificacao,
            "impedimento": impedimentos_por_user.get(user.id, ""),
            "dias": dias,
            "observacoes": "",
        })

    legenda_base_por_abreviatura = {
        item["abreviatura"]: item["situacao"]
        for item in LEGENDA_BASE_PAUTA
    }

    abreviaturas_usadas = set(legenda_temp.keys())

    legenda = [
        {
            "abreviatura": item["abreviatura"],
            "situacao": legenda_base_por_abreviatura.get(
                item["abreviatura"],
                legenda_temp.get(item["abreviatura"], ""),
            ),
        }
        for item in LEGENDA_BASE_PAUTA
        if item["abreviatura"] in abreviaturas_usadas
    ]

    extras = sorted(
        abrev
        for abrev in abreviaturas_usadas
        if abrev not in legenda_base_por_abreviatura
    )

    for abrev in extras:
        legenda.append({
            "abreviatura": abrev,
            "situacao": legenda_temp.get(abrev, ""),
        })

    return linhas, legenda


def construir_contexto_pauta_chamada(
        request,
        subunidade,
        subunidade_extenso,
        subunidade_logo,
        unidade="Regimento de Transmissões",
):
    """
    Função principal reutilizável para as Pautas de Chamada.

    Deve ser chamada pelas views específicas de cada subunidade.

    Exemplo:
        context = construir_contexto_pauta_chamada(
            request=request,
            subunidade="CCS",
            subunidade_extenso="Companhia de Comando e Serviços",
            subunidade_logo="img/logos/ccs_logo.png",
        )
    """
    tipo = request.GET.get("tipo", "pracas")

    if tipo not in TIPOS_PAUTA_VALIDOS:
        tipo = "pracas"

    segunda = pauta_chamada_parse_semana_get(request.GET.get("semana"))
    sexta = segunda + timedelta(days=4)

    feriados_semana = pauta_chamada_get_feriados_da_semana(segunda, sexta)

    dias_semana = []

    for indice in range(5):
        dia = segunda + timedelta(days=indice)
        descricao_feriado = feriados_semana.get(dia, "")

        dias_semana.append({
            "data": dia,
            "nome": NOMES_DIAS_SEMANA_PAUTA[indice]["nome"],
            "abreviado": NOMES_DIAS_SEMANA_PAUTA[indice]["abreviado"],
            "is_feriado": dia in feriados_semana,
            "feriado_descricao": descricao_feriado,
        })

    pessoas = list(
        pauta_chamada_get_pessoas_base(
            tipo=tipo,
            data_inicio_semana=segunda,
            data_fim_semana=sexta,
            subunidade=subunidade,
            unidade=unidade,
        )
    )

    user_ids = [pessoa.id for pessoa in pessoas]

    impedimentos_por_user = pauta_chamada_get_impedimentos_por_user(user_ids)

    situacoes_por_user = pauta_chamada_get_situacoes_por_user(
        user_ids=user_ids,
        data_inicio_semana=segunda,
        data_fim_semana=sexta,
    )

    linhas, legenda_situacoes = pauta_chamada_construir_linhas(
        pessoas=pessoas,
        dias_semana=dias_semana,
        impedimentos_por_user=impedimentos_por_user,
        situacoes_por_user=situacoes_por_user,
    )

    context = {
        "tipo": tipo,
        "tipo_label": {
            "pracas": "Praças",
            "graduados": "Graduados",
            "todos": "Todos",
        }.get(tipo, "Praças"),

        "dias_semana": dias_semana,
        "linhas": linhas,
        "legenda_situacoes": legenda_situacoes,

        "semana_inicio": segunda,
        "semana_fim": sexta,
        "semana_anterior": segunda - timedelta(days=7),
        "semana_seguinte": segunda + timedelta(days=7),

        "hoje": timezone.localdate(),

        "subunidade": subunidade,
        "subunidade_extenso": subunidade_extenso,
        "subunidade_logo": subunidade_logo,
        "unidade": unidade,

        "total_linhas": len(linhas),
    }

    return context
