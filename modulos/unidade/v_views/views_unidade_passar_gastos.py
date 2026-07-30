from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from modulos.unidade.models import GastosMensaisImpressao


def _formatar_mes(data):
    """
    Recebe uma data e devolve o mês no formato Jan/26, Fev/26, etc.
    """
    meses = {
        1: "Jan",
        2: "Fev",
        3: "Mar",
        4: "Abr",
        5: "Mai",
        6: "Jun",
        7: "Jul",
        8: "Ago",
        9: "Set",
        10: "Out",
        11: "Nov",
        12: "Dez",
    }

    return f"{meses[data.month]}/{str(data.year)[-2:]}"


def _criar_resumo_gasto(titulo, unidade, dados, cor_principal=None):
    """
    Cria o resumo de cada tipo de gasto.

    Exemplo:
    - Impressões
    - Água
    - Gás
    - Eletricidade
    """

    total = sum(item["valor"] for item in dados)
    media = total / len(dados) if dados else 0
    ultimo = dados[-1]["valor"] if dados else 0
    anterior = dados[-2]["valor"] if len(dados) >= 2 else 0
    variacao = ultimo - anterior

    return {
        "titulo": titulo,
        "unidade": unidade,
        "total": round(total, 2),
        "media": round(media, 2),
        "ultimo": round(ultimo, 2),
        "variacao": round(variacao, 2),
        "dados": dados,
        "cor_principal": cor_principal,
    }


def _fake_data_ultimos_12_meses(valores):
    """
    Dados temporários para Água, Gás e Eletricidade.

    Depois, quando criares os models reais, basta substituir esta função
    por queries à base de dados.
    """

    meses = [
        "Ago/25", "Set/25", "Out/25", "Nov/25",
        "Dez/25", "Jan/26", "Fev/26", "Mar/26",
        "Abr/26", "Mai/26", "Jun/26", "Jul/26",
    ]

    dados = []

    for mes, valor in zip(meses, valores):
        dados.append({
            "mes": mes,
            "valor": valor,
        })

    return dados


@login_required(login_url="/login/")
def unidade_passar_gastos(request):
    """
    Dashboard de gastos mensais da unidade.

    Para já:
    - Impressões vem do model real GastosMensaisImpressao;
    - Água, Gás e Eletricidade usam fake data;
    - Tudo fica preparado para no futuro trocar fake data por models reais.
    """

    impressoes_queryset = GastosMensaisImpressao.objects.all().order_by("-data")[:12]
    impressoes_queryset = list(reversed(impressoes_queryset))

    dados_impressoes = []

    for registo in impressoes_queryset:
        pb = registo.pb or 0
        cores = registo.cores or 0

        dados_impressoes.append({
            "mes": _formatar_mes(registo.data),
            "valor": pb + cores,
            "pb": pb,
            "cores": cores,
        })

    gastos_dashboard = {
        "impressoes": _criar_resumo_gasto(
            titulo="Impressões",
            unidade="impressões",
            dados=dados_impressoes,
        ),

        "agua": _criar_resumo_gasto(
            titulo="Água",
            unidade="m³",
            dados=_fake_data_ultimos_12_meses([
                124, 118, 132, 127,
                140, 136, 129, 144,
                151, 148, 156, 149,
            ]),
        ),

        "gas": _criar_resumo_gasto(
            titulo="Gás",
            unidade="m³",
            dados=_fake_data_ultimos_12_meses([
                82, 79, 95, 108,
                132, 146, 139, 118,
                92, 76, 68, 71,
            ]),
        ),

        "eletricidade": _criar_resumo_gasto(
            titulo="Eletricidade",
            unidade="kWh",
            dados=_fake_data_ultimos_12_meses([
                2450, 2380, 2525, 2690,
                2840, 2965, 2890, 2740,
                2610, 2550, 2665, 2720,
            ]),
        ),
    }

    ultima_atualizacao = GastosMensaisImpressao.objects.order_by("-data").first()

    context = {
        "gastos_dashboard": gastos_dashboard,
        "ultima_atualizacao": ultima_atualizacao,
    }

    return render(
        request,
        "unidade/passar/gastos_mensais/index.html",
        context
    )


