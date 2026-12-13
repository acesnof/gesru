"""Parque Informático — planos de manutenção (periódicos, por material), intervenções (execuções dos planos e
intervenções inopinadas) e histórico de cada material."""
from __future__ import annotations

from datetime import timedelta

from django.db import transaction
from django.db.models import Count
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_GET

from ..forms import ExecucaoPlanoForm, IntervencaoForm, PlanoManutencaoForm
from ..models import (
    TIPOS_MANUTENCAO_PI,
    DistribuicaoMaterialInformatico,
    IntervencaoMaterialInformatico as Intervencao,
    MaterialInformatico,
    PlanoManutencaoMaterialInformatico as Plano,
)
from .views_unidade_gestao_parque_informatico import T, acesso_parque, ids_de, ident_material, joins_pessoa, modal, ok

M = "manutencao/modals/"
ORDEM_SITUACAO = {"atraso": 0, "a_vencer": 1, "em_dia": 2, "concluido": 3, "inativo": 4}


def _qs_planos():
    return Plano.objects.select_related("material", "tecnico", *joins_pessoa("tecnico")).annotate(n_execucoes=Count("execucoes"))


def _qs_intervencoes():
    return Intervencao.objects.select_related("material", "plano", "ticket", "tecnico", *joins_pessoa("tecnico"))


def _ordenar_planos(planos):
    return sorted(planos, key=lambda p: (ORDEM_SITUACAO[p.situacao], p.data_proxima or p.data_ultima or p.data_primeira))


def totais_manutencao(hoje=None):
    """Indicadores usados na página da manutenção, no Parque Informático e no dashboard."""
    hoje = hoje or timezone.localdate()
    ativos = Plano.objects.filter(ativo=True)
    return {
        "planos": ativos.exclude(data_proxima=None).count(),
        "atraso": ativos.filter(data_proxima__lt=hoje).count(),
        "a_vencer": ativos.filter(data_proxima__gte=hoje, data_proxima__lte=hoje + timedelta(days=Plano.DIAS_A_VENCER)).count(),
        "execucoes_ano": Intervencao.objects.filter(plano__isnull=False, data__year=hoje.year).count(),
        "inopinadas_ano": Intervencao.objects.filter(plano__isnull=True, data__year=hoje.year).count(),
        "materiais_com_plano": ativos.values("material").distinct().count(),
    }


# ---------------------------------------------------------------------
# Página
# ---------------------------------------------------------------------
@acesso_parque
def unidade_gestao_parque_informatico_manutencao(request):
    hoje = timezone.localdate()
    anos = sorted({d.year for d in Intervencao.objects.dates("data", "year")} | {hoje.year}, reverse=True)
    return render(request, T + "manutencao/index.html", {
        "totais": totais_manutencao(hoje), "ano": hoje.year, "anos": anos, "tipos": TIPOS_MANUTENCAO_PI,
    })


@acesso_parque
@require_GET
def parque_informatico_manutencao_planos_tabela(request):
    planos = _ordenar_planos(_qs_planos())
    return JsonResponse({"html": render_to_string(T + "manutencao/partials/planos.html", {"planos": planos}, request=request)})


@acesso_parque
@require_GET
def parque_informatico_manutencao_intervencoes_tabela(request):
    intervencoes = _qs_intervencoes().order_by("-data", "-id")
    return JsonResponse({"html": render_to_string(T + "manutencao/partials/intervencoes.html", {"intervencoes": intervencoes}, request=request)})


# ---------------------------------------------------------------------
# Planos
# ---------------------------------------------------------------------
def _plano_modal(request, form, titulo, action, plano=None):
    return modal(request, M + "plano_form.html", {"form": form, "titulo": titulo, "action": action, "plano": plano})


@acesso_parque
def parque_informatico_plano_adicionar(request):
    """Cria o mesmo plano para um ou vários materiais (um plano por material, cada um com o seu calendário)."""
    action = reverse("parque_informatico_plano_adicionar")
    titulo = "Novo plano de manutenção"
    if request.method == "POST":
        form = PlanoManutencaoForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                for material in form.cleaned_data["materiais"]:
                    plano = form.save(commit=False)
                    plano.pk = None
                    plano._state.adding = True
                    plano.material = material
                    plano.criado_por = request.user
                    plano.save()
            return ok()
        return _plano_modal(request, form, titulo, action)
    inicial = {"materiais": ids_de(request.GET.get("ids")), "data_primeira": timezone.localdate(), "periodicidade_meses": 12}
    return _plano_modal(request, PlanoManutencaoForm(initial=inicial), titulo, action)


@acesso_parque
def parque_informatico_plano_editar(request, pk):
    plano = get_object_or_404(Plano.objects.select_related("material"), pk=pk)
    action = reverse("parque_informatico_plano_editar", args=[pk])
    if request.method == "POST":
        form = PlanoManutencaoForm(request.POST, instance=plano)
        if form.is_valid():
            form.save()
            return ok()
        return _plano_modal(request, form, "Editar plano de manutenção", action, plano)
    return _plano_modal(request, PlanoManutencaoForm(instance=plano), "Editar plano de manutenção", action, plano)


@acesso_parque
def parque_informatico_plano_apagar(request, pk):
    plano = get_object_or_404(_qs_planos(), pk=pk)
    if request.method == "POST":
        plano.delete()
        return ok()
    return modal(request, "modals/apagar.html", {
        "titulo": "Apagar plano de manutenção",
        "pergunta": "Tem a certeza de que pretende apagar este plano de manutenção?",
        "detalhes": [plano.designacao, ident_material(plano.material)],
        "aviso": (f"As {plano.n_execucoes} execução(ões) já registadas ficam no histórico do material como intervenções sem plano. "
                  "Se o plano só deixou de se aplicar, pode antes desativá-lo (Editar).") if plano.n_execucoes else "",
        "action": reverse("parque_informatico_plano_apagar", args=[pk]),
    })


@acesso_parque
@require_GET
def parque_informatico_plano_detalhe(request, pk):
    plano = get_object_or_404(_qs_planos().select_related("criado_por"), pk=pk)
    execucoes = plano.execucoes.select_related("tecnico", *joins_pessoa("tecnico")).order_by("-data", "-id")
    return modal(request, M + "plano_detalhe.html", {"plano": plano, "execucoes": execucoes, "ident": ident_material(plano.material)})


@acesso_parque
def parque_informatico_plano_executar(request):
    """Regista a execução de planos de manutenção numa data (uma intervenção por plano).

    ?ids=<planos> abre com esses planos; ?materiais=<materiais> mostra os planos ativos desses materiais, já marcados
    os que estão em atraso ou a vencer. Em ambos os casos escolhe-se nas caixas o que foi feito.
    """
    dados = request.POST if request.method == "POST" else request.GET
    ids_planos, ids_materiais = ids_de(dados.get("ids")), ids_de(dados.get("materiais"))
    planos = Plano.objects.select_related("material", "tecnico").filter(ativo=True).exclude(data_proxima=None)
    planos = planos.filter(material_id__in=ids_materiais) if ids_materiais else planos.filter(pk__in=ids_planos)
    planos = list(planos.order_by("material__tipo", "material__sn", "data_proxima", "designacao"))

    if request.method == "POST":
        escolhidos = set(ids_de(",".join(request.POST.getlist("planos"))))
        marcados = escolhidos
    elif ids_materiais:
        urgentes = {p.pk for p in planos if p.situacao in ("atraso", "a_vencer")}
        marcados = urgentes or {p.pk for p in planos}
    else:
        marcados = {p.pk for p in planos}
    for p in planos:
        p.marcado = p.pk in marcados

    n_materiais = len({p.material_id for p in planos})
    contexto = {
        "planos": planos, "ids": ",".join(map(str, ids_planos)), "materiais": ",".join(map(str, ids_materiais)),
        "n_materiais": n_materiais, "action": reverse("parque_informatico_plano_executar"),
        "titulo": "Registar execução" + (f" · {n_materiais} equipamentos" if n_materiais > 1 else ""),
        "url_plano": reverse("parque_informatico_plano_adicionar") + "?ids=" + ",".join(map(str, ids_materiais)),
        "url_inopinada": reverse("parque_informatico_intervencao_adicionar") + "?ids=" + ",".join(map(str, ids_materiais)),
    }

    if request.method == "POST":
        form = ExecucaoPlanoForm(request.POST)
        selecionados = [p for p in planos if p.marcado]
        if form.is_valid() and not selecionados:
            form.add_error(None, "Marque pelo menos um plano que tenha sido feito.")
        if form.is_valid():
            dados_form = form.cleaned_data
            with transaction.atomic():
                for plano in selecionados:
                    Intervencao.objects.create(  # o save() atualiza a última/próxima data do plano
                        material=plano.material, plano=plano, tipo=plano.tipo, titulo=plano.designacao, data=dados_form["data"],
                        descricao=dados_form["descricao"], tecnico=dados_form["tecnico"] or plano.tecnico,
                        entidade_externa=dados_form["entidade_externa"], criado_por=request.user,
                    )
                form.atualizar_material({p.material_id: p.material for p in selecionados}.values())
            return ok()
        return modal(request, M + "execucao_form.html", {**contexto, "form": form})

    tecnicos = {p.tecnico_id for p in planos if p.marcado}
    form = ExecucaoPlanoForm(initial={"data": timezone.localdate(), "tecnico": tecnicos.pop() if len(tecnicos) == 1 else None})
    return modal(request, M + "execucao_form.html", {**contexto, "form": form})


# ---------------------------------------------------------------------
# Intervenções
# ---------------------------------------------------------------------
def _intervencao_modal(request, form, titulo, action, obj=None):
    return modal(request, M + "intervencao_form.html", {"form": form, "titulo": titulo, "action": action, "obj": obj})


@acesso_parque
def parque_informatico_intervencao_adicionar(request):
    """Intervenção inopinada (sem plano) num ou em vários materiais."""
    action = reverse("parque_informatico_intervencao_adicionar")
    titulo = "Registar intervenção inopinada"
    if request.method == "POST":
        form = IntervencaoForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                for material in form.cleaned_data["materiais"]:
                    obj = form.save(commit=False)
                    obj.pk = None
                    obj._state.adding = True
                    obj.material = material
                    obj.criado_por = request.user
                    obj.save()
                form.atualizar_material(form.cleaned_data["materiais"])
            return ok()
        return _intervencao_modal(request, form, titulo, action)
    form = IntervencaoForm(initial={"materiais": ids_de(request.GET.get("ids"))})
    return _intervencao_modal(request, form, titulo, action)


@acesso_parque
def parque_informatico_intervencao_editar(request, pk):
    obj = get_object_or_404(_qs_intervencoes(), pk=pk)
    action = reverse("parque_informatico_intervencao_editar", args=[pk])
    titulo = "Editar execução do plano" if obj.plano_id else "Editar intervenção"
    if request.method == "POST":
        form = IntervencaoForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            return ok()
        return _intervencao_modal(request, form, titulo, action, obj)
    return _intervencao_modal(request, IntervencaoForm(instance=obj), titulo, action, obj)


@acesso_parque
def parque_informatico_intervencao_apagar(request, pk):
    obj = get_object_or_404(_qs_intervencoes(), pk=pk)
    if request.method == "POST":
        obj.delete()  # recalcula a próxima data do plano
        return ok()
    return modal(request, "modals/apagar.html", {
        "titulo": "Apagar intervenção",
        "pergunta": "Tem a certeza de que pretende apagar este registo?",
        "detalhes": [f"{obj.data:%d/%m/%Y} · {obj.titulo}", ident_material(obj.material)],
        "aviso": "É uma execução de um plano: a próxima data do plano volta a ser calculada." if obj.plano_id else "",
        "action": reverse("parque_informatico_intervencao_apagar", args=[pk]),
    })


# ---------------------------------------------------------------------
# Histórico de um material
# ---------------------------------------------------------------------
@acesso_parque
def parque_informatico_material_historico(request, pk):
    material = get_object_or_404(MaterialInformatico, pk=pk)
    distribuicao = (
        DistribuicaoMaterialInformatico.objects
        .select_related("pessoa_atribuicao", *joins_pessoa("pessoa_atribuicao"), "local_atribuicao", "guia_item__guia")
        .filter(material=material).order_by("-data_atribuicao", "-pk").first()
    )
    planos = _ordenar_planos(_qs_planos().filter(material=material))
    intervencoes = list(_qs_intervencoes().filter(material=material).order_by("-data", "-id"))
    resumo = {
        "planos": sum(1 for p in planos if p.ativo and p.data_proxima),
        "atraso": sum(1 for p in planos if p.situacao == "atraso"),
        "proxima": min((p.data_proxima for p in planos if p.ativo and p.data_proxima), default=None),
        "ultima": intervencoes[0].data if intervencoes else None,
        "inopinadas": sum(1 for i in intervencoes if i.inopinada),
    }
    return render(request, T + "manutencao/historico.html", {
        "material": material, "ident": ident_material(material), "distribuicao": distribuicao,
        "planos": planos, "intervencoes": intervencoes, "resumo": resumo, "hoje": timezone.localdate(),
    })
