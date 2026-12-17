import os
import re
import datetime

from django.conf import settings
from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from contextlib import closing
from openpyxl import load_workbook

from modulos.infoboard.models import *
from modulos.gestao.filters import *
import datetime as _dt  # módulo (as importações com * acima trazem a classe datetime com o mesmo nome)


# ============================================================
# CONFIGURAÇÃO DAS ESCALAS DO INFOBOARD
# ============================================================

ESCALAS_INFOBOARD_CONFIG = {
    "OfSupAss": {
        "prefix": "of_sup_ass",
        "tipo": "oficiais",
        "sheet": "Oficial Sup Assistência",
        "ef_col": "B",
        "res_col": "F",
    },
    "GradDia": {
        "prefix": "grad_dia",
        "tipo": "oficiais",
        "sheet": "Graduado de Dia",
        "ef_col": "B",
        "res_col": "F",
    },
    "OfDia": {
        "prefix": "of_dia",
        "tipo": "oficiais",
        "sheet": "Oficial de Dia",
        "ef_col": "B",
        "res_col": "F",
    },
    "CmdtGuarda_SargDia": {
        "prefix": "cmdt_guarda_sarg_dia",
        "tipo": "sargentos",
        "sheet": "Cmdt Guarda_Sarg Dia",
        "ef_col": "B",
        "res_col": "F",
    },
    "CmdtGuarda": {
        "prefix": "cmdt_guarda",
        "tipo": "sargentos",
        "sheet": "Comandante da Guarda",
        "ef_col": "B",
        "res_col": "F",
    },
    "SargDia": {
        "prefix": "sarg_dia",
        "tipo": "sargentos",
        "sheet": "Sargento de Dia",
        "ef_col": "B",
        "res_col": "F",
    },
    "PlGuarda": {
        "prefix": "pl_guarda",
        "tipo": "pracas",
        "sheet": "Plantão da Guarda",
        "ef_col": "B",
        "res_col": "F",
    },
    "CondDia": {
        "prefix": "cond_dia",
        "tipo": "pracas",
        "sheet": "Condutor de Dia",
        "ef_col": "B",
        "res_col": "F",
    },
    "SocorDia": {
        "prefix": "socor_dia",
        "tipo": "pracas",
        "sheet": "Socorrista de Dia",
        "ef_col": "B",
        "res_col": "C",
    },
    "QuartAMG": {
        "prefix": "quart_amg",
        "tipo": "pracas",
        "sheet": "Quarteleiro AMG",
        "ef_col": "B",
        "res_col": "C",
    },
}


def get_infoboard_escalas_servico_context():
    """
    Prepara todo o contexto das escalas de serviço do Infoboard.

    Esta função é reutilizada em:
    - infoboard_visualizacao
    - autenticacao_inicio

    Assim, as escalas vistas na página inicial são exatamente as mesmas
    que estão a passar no Infoboard.
    """

    hoje = timezone.now().date()
    feriados = set(FeriadosGlobal.objects.values_list("data", flat=True))

    escalas = EscalasServico.objects.filter(
        Q(ativa=True) & Q(infoboard=True)
    ).order_by("infoboard_posicao")

    filename = "previsao_escalas_servico_trocas_destrocas.xlsx"
    path = os.path.join(settings.MEDIA_ROOT, "excel_files", filename)

    erro_sheetnames = 1

    ctx_calc = {}

    # ============================================================
    # DEFAULTS SE O EXCEL NÃO EXISTIR OU ESTIVER ERRADO
    # ============================================================

    for i in range(1, 11):
        ctx_calc[f"d{i}c"] = hoje
        ctx_calc[f"d{i}b"] = hoje
        ctx_calc[f"d{i}c_erro_data"] = 0
        ctx_calc[f"ar_d{i}c"] = hoje.isoweekday() in (6, 7) or hoje in feriados

    for config in ESCALAS_INFOBOARD_CONFIG.values():
        prefix = config["prefix"]

        for i in range(1, 11):
            ctx_calc[f"d{i}e_{prefix}"] = "N/A"
            ctx_calc[f"d{i}r_{prefix}"] = "N/A"

    # ============================================================
    # LEITURA DO EXCEL
    # ============================================================

    def norm_date(value):
        if value is None or value == "":
            return None, 1

        if isinstance(value, _dt.datetime):
            return value.date(), 0

        if isinstance(value, _dt.date):
            return value, 0

        return None, 1

    if os.path.exists(path):
        try:
            # Apenas os valores das celulas sao usados; ignorar desenhos do Excel.
            with closing(load_workbook(path, data_only=True, read_only=True)) as wb:

                required_sheets = {
                    config["sheet"]
                    for config in ESCALAS_INFOBOARD_CONFIG.values()
                }

                if required_sheets.issubset(set(wb.sheetnames)):
                    erro_sheetnames = 0

                    # As datas são lidas pela primeira escala base
                    ws_base = wb["Oficial Sup Assistência"]

                    for idx, row in enumerate(range(2, 12), start=1):
                        value = ws_base[f"A{row}"].value
                        data, erro = norm_date(value)

                        if data is None:
                            data = hoje

                        ctx_calc[f"d{idx}c"] = data
                        ctx_calc[f"d{idx}b"] = data
                        ctx_calc[f"d{idx}c_erro_data"] = erro
                        ctx_calc[f"ar_d{idx}c"] = data.isoweekday() in (6, 7) or data in feriados

                    # Efetivo / Reserva por escala
                    for config in ESCALAS_INFOBOARD_CONFIG.values():
                        ws = wb[config["sheet"]]
                        prefix = config["prefix"]
                        ef_col = config["ef_col"]
                        res_col = config["res_col"]

                        for idx, row in enumerate(range(2, 12), start=1):
                            ctx_calc[f"d{idx}e_{prefix}"] = ws[f"{ef_col}{row}"].value
                            ctx_calc[f"d{idx}r_{prefix}"] = ws[f"{res_col}{row}"].value

        except Exception:
            erro_sheetnames = 1

    # ============================================================
    # LISTA LIMPA PARA O MODAL DA PÁGINA INICIAL
    # ============================================================

    infoboard_escalas_servico = []

    for escala in escalas:
        config = ESCALAS_INFOBOARD_CONFIG.get(escala.abreviatura)

        if not config:
            continue

        prefix = config["prefix"]

        linhas = []

        for i in range(1, 11):
            linhas.append({
                "data": ctx_calc[f"d{i}c"],
                "ar": ctx_calc[f"ar_d{i}c"],
                "efetivo": ctx_calc[f"d{i}e_{prefix}"],
                "reserva": ctx_calc[f"d{i}r_{prefix}"],
            })

        infoboard_escalas_servico.append({
            "id": escala.id,
            "nome": escala.nome,
            "abreviatura": escala.abreviatura,
            "posicao": escala.infoboard_posicao,
            "tipo": config["tipo"],
            "linhas": linhas,
        })

    erro_datas = any(
        ctx_calc[f"d{i}c_erro_data"] == 1
        for i in range(1, 11)
    )

    context = {
        "hoje": hoje,
        "escalas": escalas,
        "erro_sheetnames": erro_sheetnames,
        "infoboard_escalas_servico": infoboard_escalas_servico,
        "infoboard_escalas_manutencao": erro_sheetnames == 1 or erro_datas,
    }

    # Mantém compatibilidade total com o teu infoboard.html atual
    for i in range(1, 11):
        context[f"d{i}c"] = ctx_calc[f"d{i}c"]
        context[f"d{i}b"] = ctx_calc[f"d{i}b"]
        context[f"d{i}c_erro_data"] = ctx_calc[f"d{i}c_erro_data"]
        context[f"ar_d{i}c"] = ctx_calc[f"ar_d{i}c"]

    for config in ESCALAS_INFOBOARD_CONFIG.values():
        prefix = config["prefix"]

        for i in range(1, 11):
            context[f"d{i}e_{prefix}"] = ctx_calc[f"d{i}e_{prefix}"]
            context[f"d{i}r_{prefix}"] = ctx_calc[f"d{i}r_{prefix}"]

    return context


PAMEEX_GRAUS = {
    "Verde": {"cor": "#1ab394", "risco": "Risco Baixo", "aprontamento": "em 72 horas"},
    "Azul": {"cor": "#1c84c6", "risco": "Risco Moderado", "aprontamento": "em 24 horas"},
    "Amarelo": {"cor": "#d4c800", "risco": "Risco Alto", "aprontamento": "em 12 horas"},
    "Laranja": {"cor": "#f38e43", "risco": "Risco Elevado", "aprontamento": "em 6 horas"},
    "Vermelho": {"cor": "#ed5565", "risco": "Risco Extremo", "aprontamento": "de imediato"},
}


_PESSOA_ESCALA = re.compile(r"\(\d+\)")  # (1), (2): pessoas de serviço no mesmo dia
_NIM_ESCALA = re.compile(r"\b\d{6,9}\b")
_TROCA_ESCALA = re.compile(r"\s+(PT|PD)\s+")


def _identificacao_escala(valor):
    """Célula do Excel → linhas a mostrar: cada pessoa ((1), (2), …) numa linha, sem NIM.
    Numa troca («A PT B» / «A PD B»), «A» fica com a indicação PT/PD e «B» na linha de baixo."""
    texto = " ".join(_NIM_ESCALA.sub(" ", str(valor or "")).split())
    linhas = []
    for pessoa in _PESSOA_ESCALA.split(texto):
        partes = _TROCA_ESCALA.split(" " + pessoa.strip() + " ")
        # partes = [A, "PT", B, "PD", C, …]
        for indice in range(0, len(partes), 2):
            nome = partes[indice].strip()
            troca = partes[indice + 1] if indice + 1 < len(partes) else ""
            if nome:
                linhas.append({"nome": nome, "troca": troca})
    return linhas


HORA_TROCA_SERVICO = _dt.time(9, 30)


def _dia_servico_atual(agora=None):
    """O serviço entra e sai às 09h30: antes dessa hora ainda está de serviço o pessoal do dia anterior."""
    agora = timezone.localtime(agora or timezone.now())
    dia = agora.date()
    return dia - _dt.timedelta(days=1) if agora.time() < HORA_TROCA_SERVICO else dia


def _telefones_servico_diario():
    """Telemóveis de serviço lidos da Lista Telefónica da Unidade (grupo «Serviço Diário»)."""
    try:
        from modulos.unidade.models import ListaTelefonicaEditavel
        lista = ListaTelefonicaEditavel.objects.filter(chave="unidade").first()
        grupos = (lista.conteudo or {}).get("grupos", []) if lista else []
    except Exception:
        return {}
    contactos = []
    for grupo in grupos:
        if "servi" in str(grupo.get("nome", "")).lower() and "di" in str(grupo.get("nome", "")).lower():
            contactos += grupo.get("contactos", [])
            for sub in grupo.get("subgrupos", []):
                contactos += sub.get("contactos", [])
    telefones = {}
    for contacto in contactos:
        nome = " ".join(str(contacto.get("nome", "")).lower().split())
        numero = str(contacto.get("movel") or "").strip() or str(contacto.get("militar") or "").strip()
        if not numero:
            continue
        if "oficial dia" in nome or "oficial de dia" in nome or "graduado" in nome:
            telefones.setdefault("graduado", numero)
        elif "comandante da guarda" in nome:
            telefones.setdefault("guarda", numero)
    return telefones


def _pessoal_servico(dia):
    """Pessoal de serviço do registo de escala do dia (Comando › Secr. Comando › Escalas Serviço)."""
    from modulos.administracao.models import EscalasServicoRegistoEscala
    registo = EscalasServicoRegistoEscala.objects.filter(dia=dia).first()
    if not registo:
        return []
    telefones = _telefones_servico_diario()
    funcoes = []
    for item in registo.itens.select_related("escala_servico").order_by("escala_servico__ordem", "indice"):
        efetivo = " ".join(_NIM_ESCALA.sub(" ", item.efetivo or "").split())
        if not efetivo:
            continue
        pessoas = [{"nome": efetivo, "troca": item.pt_pd or ""}]
        if item.pt_pd and item.efetivo_pt_pd:
            pessoas.append({"nome": " ".join(_NIM_ESCALA.sub(" ", item.efetivo_pt_pd).split()), "troca": ""})
        if item.efetivo_inopinado:
            pessoas.append({"nome": " ".join(_NIM_ESCALA.sub(" ", item.efetivo_inopinado).split()), "troca": "INOP"})
        escala = item.escala_servico
        if funcoes and funcoes[-1]["id"] == escala.id:
            funcoes[-1]["pessoas"] += pessoas
            continue
        nome = escala.nome.lower()
        telefone = telefones.get("graduado") if "graduado" in nome or "oficial dia" in nome else (
            telefones.get("guarda") if "comandante da guarda" in nome else "")
        digitos = re.sub(r"\D", "", telefone or "")
        if len(digitos) == 9:
            telefone = f"{digitos[:3]} {digitos[3:6]} {digitos[6:]}"
        funcoes.append({"id": escala.id, "nome": escala.nome, "pessoas": pessoas, "telefone": telefone or ""})
    return funcoes


def _graficos_gastos_infoboard():
    """Gráficos das Impressões (últimos 6 meses) e da Água (últimos 30 dias), iguais aos dos Gastos Mensais da Unidade
    (só registos verificados pela SecLog). Se algo falhar, o Infoboard continua sem os gráficos."""
    try:
        from modulos.unidade.v_views.views_unidade_passar_gastos import _graficos

        hoje = timezone.localdate()
        dados = _graficos(hoje - _dt.timedelta(days=29), hoje, por_defeito=True)
        return {
            "periodo": dados["periodo"],
            "areas": {chave: dados["areas"][chave] for chave in ("impressoes", "agua")},
        }
    except Exception:
        return None


def infoboard_visualizacao(request):
    escalas_context = get_infoboard_escalas_servico_context()

    servicos = Servicos.objects.all()

    informacao_ativa = InformacaoImportante.objects.filter(
        Q(data_inicio__lte=timezone.now()) &
        Q(data_fim__gte=timezone.now())
    )

    em_visualizacao = ControloVisualizacaoFotos.objects.filter(controlo=True)

    fotos = Fotos.objects.all()

    noticias = Noticias.objects.filter(atividade="1")

    for noticia in noticias:
        noticia.fotos_list = [
            foto
            for foto in [noticia.foto1, noticia.foto2, noticia.foto3]
            if foto
        ]

    estado_alerta = get_object_or_404(SOISEstadoAlerta, id=1)
    pameex = get_object_or_404(SOISEstadoPameex, id=1)

    aniversarios = PessoaVinculadaNaturalidade.objects.filter(
        Q(data_nascimento__day=timezone.now().day) &
        Q(data_nascimento__month=timezone.now().month) &
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")
        )
    ).order_by(
        "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa"
    )

    ementa_hoje = Ementa.objects.filter(data=timezone.localdate()).first()

    # escalas de 2 em 2 (cada página do lado direito mostra duas escalas)
    # a escala a rolar só mostra a previsão dos dias seguintes ao serviço em curso
    dia_servico = _dia_servico_atual()
    escalas_lista = []
    for escala in escalas_context["infoboard_escalas_servico"]:
        escala["linhas"] = [linha for linha in escala["linhas"] if linha["data"] > dia_servico]
        for linha in escala["linhas"]:
            linha["efetivo_id"] = _identificacao_escala(linha["efetivo"])
            linha["reserva_id"] = _identificacao_escala(linha["reserva"])
        if escala["linhas"]:
            escalas_lista.append(escala)
    escalas_paginas = [escalas_lista[i:i + 2] for i in range(0, len(escalas_lista), 2)]

    context = {
        **escalas_context,

        "escalas_paginas": escalas_paginas,
        "dia_servico": dia_servico,
        "dia_saida_servico": dia_servico + _dt.timedelta(days=1),
        "pessoal_servico": _pessoal_servico(dia_servico),
        "graficos_gastos": _graficos_gastos_infoboard(),
        "pameex_grau": PAMEEX_GRAUS.get(pameex.grau_prontidao),
        "ementa_hoje": ementa_hoje,

        "servicos": servicos,
        "em_visualizacao": em_visualizacao,
        "fotos": fotos,
        "noticias": noticias,
        "estado_alerta": estado_alerta,
        "pameex": pameex,
        "aniversarios": aniversarios,
        "informacao_ativa": informacao_ativa,
    }

    return render(request, "infoboard/visualizacao/infoboard.html", context)