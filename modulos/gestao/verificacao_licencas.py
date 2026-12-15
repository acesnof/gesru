from datetime import datetime

from django.core.paginator import Paginator
from django.db.models import CharField, Func, Q, Value
from django.shortcuts import render

from modulos.pessoas.vinculadas.models import PessoaVinculadaSituacaoDiariaIndividual


TEMPLATES = "gestao/comum/situacoes_diarias/gestao/individual/dias_merito_dispensa"
TITULOS = {
    "merito": "Licença por Mérito",
    "merito_fnd": "Licença por Mérito FND",
    "dispensa": "Dispensa",
}


def dias_licenca(licenca):
    """N.º de dias de um período (licença), segundo a regra de contagem do artigo."""
    if not (licenca.data_hora_inicio and licenca.data_hora_fim):
        return None
    regra = licenca.artigo.observacoes if licenca.artigo else None
    if regra == "Artigo referidos a toque de ordem do dia útil anterior":
        return (
            licenca.dias_uteis_comeca_proprio_dia
            if licenca.continuacao_licenca else licenca.dias_uteis_comeca_dia_anterior
        )
    if not licenca.continuacao_licenca:
        if regra and regra.replace("08.30", "08h30") == "Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)":
            return licenca.dias_uteis_comeca_proprio_dia
        if regra == "Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)":
            return licenca.dias_corridos_comeca_proprio_dia
    return None


def anexar_periodos(registos, utilizador_id):
    """Junta a cada dia de mérito/dispensa os períodos (licenças) que lhe estão associados."""
    registos = list(registos)
    por_registo = {registo.pk: [] for registo in registos}
    licencas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        user_id=utilizador_id, gestao_dia_merito_id__in=por_registo
    ).select_related("artigo", "situacao_diaria").order_by("data_hora_inicio", "pk")
    for licenca in licencas:
        por_registo[licenca.gestao_dia_merito_id].append({"licenca": licenca, "dias": dias_licenca(licenca)})
    for registo in registos:
        registo.periodos = por_registo[registo.pk]
    return registos


def dados_verificacao_licenca(registo, utilizador_id, tipo):
    licencas = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        user_id=utilizador_id, gestao_dia_merito_id=registo.pk
    ).select_related("artigo", "situacao_diaria")
    periodos = [{"licenca": licenca, "dias": dias_licenca(licenca)} for licenca in licencas]

    dias_planeados = sum(periodo["dias"] or 0 for periodo in periodos)
    data_limite = None
    expirado = False
    if registo.data and tipo == "merito":
        data_limite, expirado = registo.data_limite_merito, registo.limite_merito < 0
    elif registo.data and tipo == "dispensa":
        data_limite, expirado = registo.data_limite_dispensa, registo.limite_dispensa < 0

    return {
        "licenca_titulo": TITULOS[tipo],
        "enquadramento_template": f"{TEMPLATES}/{tipo}/_enquadramento.html",
        "registo": registo,
        "data_limite": data_limite,
        "expirado": expirado,
        "periodos": periodos,
        "dias_planeados": dias_planeados,
        "dias_por_planear": (registo.numero_dias or 0) - dias_planeados,
    }


def paginar_historico_licencas(request, queryset):
    pesquisa = request.GET.get("q", "").strip()[:200]
    acentuadas = "áàâãéêíóôõúüçÁÀÂÃÉÊÍÓÔÕÚÜÇ"
    simples = "aaaaeeiooouucAAAAEEIOOOUUC"
    if pesquisa:
        def sem_acentos(campo):
            return Func(campo, Value(acentuadas), Value(simples), function="TRANSLATE", output_field=CharField())

        queryset = queryset.alias(
            pesquisa_nome=sem_acentos("user__pessoa_vinculada__nome"),
            pesquisa_tipo=sem_acentos("tipo"),
            pesquisa_observacoes=sem_acentos("observacoes"),
        )
    for termo in pesquisa.split():
        sem_acento = termo.translate(str.maketrans(acentuadas, simples))
        criterio = (
            Q(user__username__icontains=termo)
            | Q(pesquisa_nome__icontains=sem_acento)
            | Q(user__pessoa_vinculada__apelido_em_uso__icontains=termo)
            | Q(pesquisa_tipo__icontains=sem_acento)
            | Q(ordem_servico__icontains=termo)
            | Q(pesquisa_observacoes__icontains=sem_acento)
            | Q(data__icontains=termo)
            | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura__icontains=termo)
        )
        try:
            criterio |= Q(data=datetime.strptime(termo, "%d/%m/%Y").date())
        except ValueError:
            pass
        queryset = queryset.filter(criterio)
    queryset = queryset.select_related(
        "user__pessoa_vinculada",
        "user__pessoa_vinculada_foto",
        "user__pessoa_vinculada_identificacao__posto_categoria_civil",
        "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
        "user__pessoa_vinculada_identificacao__extensao_posto",
        "user__pessoa_vinculada_identificacao__situacao_geral",
        "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
    ).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa", "pk")
    return {"historico_pagina": Paginator(queryset, 50).get_page(request.GET.get("pagina")), "pesquisa": pesquisa}


def render_adicionar_periodo(request, user, form, tipo):
    ajax = request.headers.get("X-Situacao-Modal") == "1"
    template = "_adicionar_periodo_modal.html" if ajax else "adicionar_periodo.html"
    escolher_artigo = tipo == "merito_fnd"
    nomes_ocultos = ["user", "situacao_diaria", "gestao_dia_merito", "continuacao_licenca"]
    if not escolher_artigo:
        nomes_ocultos.append("artigo")
    for nome in nomes_ocultos:
        valor_inicial = form.initial.get(nome, form.fields[nome].initial)
        if isinstance(valor_inicial, dict):
            form.initial[nome] = valor_inicial["id"]

    return render(request, f"{TEMPLATES}/{template}", {
        "user": user,
        "form": form,
        "campos_ocultos": [form[nome] for nome in nomes_ocultos],
        "licenca_titulo": TITULOS[tipo],
        "escolher_artigo": escolher_artigo,
    }, status=422 if ajax and request.method == "POST" else 200)
