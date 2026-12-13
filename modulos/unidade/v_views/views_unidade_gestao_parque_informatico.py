"""Parque Informático da unidade: material, distribuição, guias de entrega e locais.

Os modais seguem o nosso modelo: as views devolvem JSON {success, html} (ou {success: False, message}),
tratado por unidade/js/parque_informatico.js. A manutenção está em views_unidade_gestao_parque_informatico_manutencao.py.
"""
from __future__ import annotations

import re
from datetime import date, timedelta
from types import SimpleNamespace
from typing import Iterable, List

import openpyxl
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.db.models import Case, Count, Max, Min, Prefetch, Q, When
from django.http import HttpResponse, HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter

from ..decorators import admin_gestao_parque_informatico
from ..forms import (
    DistribuicaoMaterialInformaticoForm,
    GuiaEntregaForm,
    LocaisAtribuicaoForm,
    MaterialInformaticoForm,
)
from ..models import (
    DistribuicaoMaterialInformatico,
    GuiaEntrega,
    GuiaEntregaArquivo,
    GuiaEntregaArquivoItem,
    GuiaEntregaItem,
    LocaisAtribuicao,
    PlanoManutencaoMaterialInformatico,
    TicketInformatica,
    IntervencaoMaterialInformatico,
    MaterialInformatico,
)

T = "unidade/gestao_parque_informatico/"
_NUM_RE = re.compile(r"^\s*(\d{1,3})\s*/\s*(\d{4})\s*$")


# ---------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------
def acesso_parque(view):
    return login_required(login_url="/login/")(
        user_passes_test(admin_gestao_parque_informatico, login_url="/acesso_negado/")(view)
    )


def _ajax(request):
    return request.headers.get("x-requested-with") == "XMLHttpRequest"


def modal(request, template, contexto):
    return JsonResponse({"success": False, "html": render_to_string(T + template, contexto, request=request)})


def aviso(request, titulo, mensagem):
    return modal(request, "modals/aviso.html", {"titulo": titulo, "mensagem": mensagem})


def ok(**extra):
    return JsonResponse({"success": True, **extra})


def erro(mensagem):
    return JsonResponse({"success": False, "message": mensagem})


def ident_material(m):
    marca_modelo = " / ".join(x for x in [m.marca, m.modelo] if x and x != "None")
    partes = [m.tipo or "", marca_modelo, f"S/N: {m.sn}" if m.sn and m.sn != "None" else ""]
    return " — ".join(p for p in partes if p)


def ids_de(texto) -> List[int]:
    return sorted({int(x) for x in str(texto or "").split(",") if x.strip().isdigit()})


PESSOA_JOINS = (
    "user",
    "user__pessoa_vinculada_identificacao__situacao_geral",
    "user__pessoa_vinculada_identificacao__situacao_atual",
    "user__pessoa_vinculada_identificacao__posto_categoria_civil",
    "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
    "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
    "user__pessoa_vinculada_colocacao__subunidade",
)


def joins_pessoa(prefixo):
    return [f"{prefixo}__{j}" for j in PESSOA_JOINS]


def _qs_distribuicoes():
    return (
        DistribuicaoMaterialInformatico.objects
        .select_related("pessoa_atribuicao", *joins_pessoa("pessoa_atribuicao"), "local_atribuicao", "guia_item__guia")
        .order_by("-data_atribuicao", "-pk")
    )


def _materiais_com_distribuicao():
    return (
        MaterialInformatico.objects
        .prefetch_related(Prefetch("distribuicaomaterialinformatico_set", queryset=_qs_distribuicoes(), to_attr="dists_ordenadas"))
        .order_by("tipo", "marca", "modelo", "sn")
    )


def _com_manutencao(qs, hoje):
    """Anota o resumo de manutenção de cada material: planos ativos, em atraso, próxima data e última intervenção."""
    ativos = Q(planos_manutencao__ativo=True, planos_manutencao__data_proxima__isnull=False)
    return qs.annotate(
        manut_planos=Count("planos_manutencao", filter=ativos, distinct=True),
        manut_atrasadas=Count("planos_manutencao", filter=ativos & Q(planos_manutencao__data_proxima__lt=hoje), distinct=True),
        manut_proxima=Min("planos_manutencao__data_proxima", filter=ativos),
        manut_ultima=Max("intervencoes__data"),
    )


# ---------------------------------------------------------------------
# Material
# ---------------------------------------------------------------------
@acesso_parque
def unidade_gestao_parque_informatico(request):
    hoje = timezone.localdate()
    from .views_unidade_gestao_parque_informatico_manutencao import totais_manutencao
    totais = MaterialInformatico.objects.aggregate(
        op=Count("pk", filter=Q(estado="OP")),
        inop=Count("pk", filter=Q(estado="INOP")),
        distribuido=Count("pk", filter=Q(distribuicaomaterialinformatico__isnull=False), distinct=True),
    )
    manutencao = totais_manutencao(hoje)
    totais["manutencao_a_vencer"] = manutencao["a_vencer"]
    totais["manutencao_atrasada"] = manutencao["atraso"]
    return render(request, T + "index.html", {"totais": totais})


@acesso_parque
@require_GET
def parque_informatico_material_tabela(request):
    """Tabela do material (AJAX). Por defeito só o estado OP; ?mostrar=inop só o INOP; ?mostrar=todos (ou mostrar_todos=1) tudo."""
    mostrar = request.GET.get("mostrar") or ("todos" if request.GET.get("mostrar_todos") in ("1", "true", "True", "yes", "sim") else "op")
    hoje = timezone.localdate()
    materiais = _com_manutencao(_materiais_com_distribuicao(), hoje)
    if mostrar == "inop":
        materiais = materiais.filter(estado="INOP")
    elif mostrar != "todos":
        materiais = materiais.filter(estado="OP")
    html = render_to_string(T + "partials/tabela_material.html", {"materiais": materiais, "hoje": hoje, "limite": hoje + timedelta(days=PlanoManutencaoMaterialInformatico.DIAS_A_VENCER)}, request=request)
    return JsonResponse({"html": html})


def _material_form(request, form, pk=None):
    return modal(request, "modals/material_form.html", {
        "form": form,
        "titulo": "Editar material" if pk else "Adicionar material",
        "action": reverse("parque_informatico_material_editar", args=[pk]) if pk else reverse("parque_informatico_material_criar"),
    })


@acesso_parque
@require_GET
def parque_informatico_material_criar_modal(request):
    return _material_form(request, MaterialInformaticoForm())


@acesso_parque
@require_POST
def parque_informatico_material_criar(request):
    form = MaterialInformaticoForm(request.POST)
    if form.is_valid():
        form.save()
        return ok()
    return _material_form(request, form)


@acesso_parque
@require_GET
def parque_informatico_material_editar_modal(request, pk):
    obj = get_object_or_404(MaterialInformatico, pk=pk)
    return _material_form(request, MaterialInformaticoForm(instance=obj), obj.pk)


@acesso_parque
@require_POST
def parque_informatico_material_editar(request, pk):
    obj = get_object_or_404(MaterialInformatico, pk=pk)
    form = MaterialInformaticoForm(request.POST, instance=obj)
    if form.is_valid():
        form.save()
        return ok()
    return _material_form(request, form, obj.pk)


@acesso_parque
@require_GET
def parque_informatico_material_apagar_modal(request, pk):
    obj = get_object_or_404(MaterialInformatico, pk=pk)
    return modal(request, "modals/apagar.html", {
        "titulo": "Apagar material",
        "pergunta": "Tem a certeza de que pretende apagar este material?",
        "detalhes": [ident_material(obj)],
        "aviso": "A distribuição e o histórico de manutenção deste material também são apagados.",
        "action": reverse("parque_informatico_material_apagar", args=[obj.pk]),
    })


@acesso_parque
@require_POST
def parque_informatico_material_apagar(request, pk):
    get_object_or_404(MaterialInformatico, pk=pk).delete()
    return ok()


@acesso_parque
@require_POST
def parque_informatico_material_exportar_excel(request):
    ids_str = (request.POST.get("ids") or "").strip()
    if not ids_str:
        return HttpResponseBadRequest("Sem IDs para exportar.")
    ids = [int(x) for x in ids_str.split(",") if x.strip().isdigit()]
    if not ids:
        return HttpResponseBadRequest("Sem IDs válidos para exportar.")

    # preservar a ordem exata enviada pela página
    ordem = Case(*[When(pk=pk, then=pos) for pos, pk in enumerate(ids)])
    qs = MaterialInformatico.objects.filter(pk__in=ids).order_by(ordem)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Parque Informático"
    headers = [
        "Tipo", "Estado", "Situação Atual", "Marca/Modelo", "S/N", "Carga", "Data de Aumento",
        "N.º da Proposta de Abate", "Data da Proposta de Abate", "Observações",
    ]
    ws.append(headers)
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(vertical="top", wrap_text=True)

    def fmt_date(d):
        return d.strftime("%d/%m/%Y") if d else ""

    for m in qs:
        marca_modelo = m.marca or ""
        if m.modelo:
            marca_modelo = f"{marca_modelo} / {m.modelo}".strip(" /")
        ws.append([
            m.tipo or "", m.estado or "", m.situacao_atual or "", marca_modelo, m.sn or "",
            "Sim" if m.carga else "Não", fmt_date(m.data_aumento), m.nr_proposta_abate or "",
            fmt_date(m.data_proposta_abate), m.observacoes or "",
        ])

    for col in range(1, len(headers) + 1):
        max_len = max(len(str(ws.cell(row=r, column=col).value or "")) for r in range(1, ws.max_row + 1))
        ws.column_dimensions[get_column_letter(col)].width = min(max_len + 2, 45)

    filename = f"parque_informatico_{timezone.now().strftime('%Y%m%d_%H%M')}.xlsx"
    response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    wb.save(response)
    return response


# ---------------------------------------------------------------------
# Distribuição
# ---------------------------------------------------------------------
@acesso_parque
def unidade_gestao_parque_informatico_distribuicao(request):
    return render(request, T + "distribuicao.html", {})


@acesso_parque
@require_GET
def parque_informatico_distribuicao_tabela(request):
    html = render_to_string(T + "partials/tabela_distribuicao.html", {"materiais": _com_manutencao(_materiais_com_distribuicao(), timezone.localdate()), "hoje": timezone.localdate(), "limite": timezone.localdate() + timedelta(days=PlanoManutencaoMaterialInformatico.DIAS_A_VENCER)}, request=request)
    return JsonResponse({"html": html})


def _material_ja_atribuido(material_id: int) -> bool:
    return DistribuicaoMaterialInformatico.objects.filter(material_id=material_id).exists()


def _distribuicao_form(request, form, titulo, action, ident_itens, botao="Gravar", ids=""):
    return modal(request, "modals/distribuicao_form.html", {
        "form": form, "titulo": titulo, "action": action, "ident_itens": ident_itens, "botao": botao, "ids": ids,
    })


@acesso_parque
@require_GET
def parque_informatico_distribuicao_editar_modal(request, dist_id):
    dist = get_object_or_404(DistribuicaoMaterialInformatico.objects.select_related("material"), pk=dist_id)
    return _distribuicao_form(
        request, DistribuicaoMaterialInformaticoForm(instance=dist), "Editar distribuição",
        reverse("parque_informatico_distribuicao_editar", args=[dist_id]), [ident_material(dist.material)] if dist.material else [],
    )


@acesso_parque
@require_POST
def parque_informatico_distribuicao_editar(request, dist_id):
    dist = get_object_or_404(DistribuicaoMaterialInformatico.objects.select_related("material"), pk=dist_id)
    form = DistribuicaoMaterialInformaticoForm(request.POST, instance=dist)
    if form.is_valid():
        form.save()
        return ok()
    return _distribuicao_form(
        request, form, "Editar distribuição", reverse("parque_informatico_distribuicao_editar", args=[dist_id]),
        [ident_material(dist.material)] if dist.material else [],
    )


@acesso_parque
@require_GET
def parque_informatico_distribuicao_apagar_modal(request, dist_id):
    dist = get_object_or_404(DistribuicaoMaterialInformatico.objects.select_related("material"), pk=dist_id)
    item_ativo = (
        GuiaEntregaItem.objects.select_related("guia")
        .filter(distribuicao=dist, guia__arquivado=False).order_by("-id").first()
    )
    contexto = {
        "titulo": "Apagar distribuição",
        "detalhes": [ident_material(dist.material)] if dist.material else [],
        "action": reverse("parque_informatico_distribuicao_apagar", args=[dist_id]),
    }
    if item_ativo:
        contexto.update(
            bloquear=True,
            pergunta=f"Não é possível apagar: esta distribuição está na guia de entrega ativa {item_ativo.guia.numero_formatado}.",
            aviso="Remova primeiro o material da guia ou arquive a guia.",
        )
    else:
        contexto["pergunta"] = "Tem a certeza de que pretende apagar esta distribuição?"
    return modal(request, "modals/apagar.html", contexto)


@acesso_parque
@require_POST
def parque_informatico_distribuicao_apagar(request, dist_id):
    dist = get_object_or_404(DistribuicaoMaterialInformatico, pk=dist_id)
    with transaction.atomic():
        itens = GuiaEntregaItem.objects.select_related("guia").select_for_update().filter(distribuicao=dist)
        item_ativo = next((it for it in itens if it.guia and not it.guia.arquivado), None)
        if item_ativo:
            if not _ajax(request):
                return redirect(reverse("unidade_gestao_parque_informatico_distribuicao"))
            return erro(
                f"Não é possível apagar: esta distribuição está associada a uma guia ativa ({item_ativo.guia.numero_formatado}). "
                f"Remova primeiro o item da guia ou arquive a guia."
            )
        # só itens em guias arquivadas -> apagar itens e depois a distribuição
        if itens.exists():
            itens.delete()
        dist.delete()
    if not _ajax(request):
        return redirect(reverse("unidade_gestao_parque_informatico_distribuicao"))
    return ok()


@acesso_parque
@require_GET
def parque_informatico_atribuir_modal(request, material_id):
    material = get_object_or_404(MaterialInformatico, pk=material_id)
    if _material_ja_atribuido(material_id):
        return aviso(request, "Atribuir material", "Este material já se encontra atribuído.")
    form = DistribuicaoMaterialInformaticoForm(initial={"data_atribuicao": timezone.localdate()})
    return _distribuicao_form(
        request, form, "Atribuir material", reverse("parque_informatico_atribuir", args=[material_id]),
        [ident_material(material)], botao="Atribuir",
    )


@acesso_parque
@require_POST
def parque_informatico_atribuir(request, material_id):
    material = get_object_or_404(MaterialInformatico, pk=material_id)
    if _material_ja_atribuido(material_id):
        return erro("Este material já se encontra atribuído.")
    form = DistribuicaoMaterialInformaticoForm(request.POST)
    if form.is_valid():
        dist = form.save(commit=False)
        dist.material = material
        dist.save()
        return ok()
    return _distribuicao_form(
        request, form, "Atribuir material", reverse("parque_informatico_atribuir", args=[material_id]),
        [ident_material(material)], botao="Atribuir",
    )


@acesso_parque
@require_GET
def parque_informatico_atribuir_varios_modal(request):
    ids = ids_de(request.GET.get("ids"))
    if not ids:
        return aviso(request, "Atribuir vários", "Não foram selecionados materiais.")
    ja = set(DistribuicaoMaterialInformatico.objects.filter(material_id__in=ids).values_list("material_id", flat=True))
    ids_validos = [i for i in ids if i not in ja]
    if not ids_validos:
        return aviso(request, "Atribuir vários", "Os materiais selecionados já estão atribuídos.")
    materiais = MaterialInformatico.objects.filter(pk__in=ids_validos).order_by("tipo", "marca", "modelo", "sn")
    form = DistribuicaoMaterialInformaticoForm(initial={"data_atribuicao": timezone.localdate()})
    return _distribuicao_form(
        request, form, f"Atribuir vários ({len(ids_validos)})", reverse("parque_informatico_atribuir_varios"),
        [ident_material(m) for m in materiais], botao="Atribuir", ids=",".join(map(str, ids_validos)),
    )


def _parse_ids_from_post(request):
    """Aceita ids="1,2,3", ids repetido, ids[]=1&ids[]=2."""
    valores = request.POST.getlist("ids") or request.POST.getlist("ids[]")
    return sorted({i for v in valores for i in ids_de(v)})


@acesso_parque
@require_POST
def parque_informatico_atribuir_varios(request):
    ids = _parse_ids_from_post(request)
    if not ids:
        return erro("Não foram recebidos materiais para atribuir.")
    form = DistribuicaoMaterialInformaticoForm(request.POST)
    if not form.is_valid():
        materiais = MaterialInformatico.objects.filter(pk__in=ids).order_by("tipo", "marca", "modelo", "sn")
        return _distribuicao_form(
            request, form, f"Atribuir vários ({len(ids)})", reverse("parque_informatico_atribuir_varios"),
            [ident_material(m) for m in materiais], botao="Atribuir", ids=",".join(map(str, ids)),
        )

    dados = form.cleaned_data
    with transaction.atomic():
        for m in MaterialInformatico.objects.select_for_update().filter(pk__in=ids):
            if DistribuicaoMaterialInformatico.objects.filter(material=m).exists():
                continue  # já atribuído: ignora
            DistribuicaoMaterialInformatico.objects.create(
                material=m,
                pessoa_atribuicao=dados.get("pessoa_atribuicao"),
                local_atribuicao=dados.get("local_atribuicao"),
                data_atribuicao=dados.get("data_atribuicao"),
                em_falta=dados.get("em_falta"),
                observacoes=dados.get("observacoes"),
            )
    return ok()


# ---------------------------------------------------------------------
# Guias de entrega
# ---------------------------------------------------------------------
def _proximo_numero_guia(ano: int) -> int:
    maior = GuiaEntrega.objects.filter(ano=ano).aggregate(m=Max("numero_seq"))["m"] or 0
    return maior + 1


@acesso_parque
@require_POST
def parque_informatico_guia_entrega_gerar(request):
    ids_raw = (request.POST.get("ids") or "").strip()
    numero_str = (request.POST.get("numero_guia") or "").strip()
    if not ids_raw:
        return HttpResponseBadRequest("Sem itens selecionados.")
    if not numero_str:
        return HttpResponseBadRequest("Falta o número da guia.")
    m = _NUM_RE.match(numero_str)
    if not m:
        return HttpResponseBadRequest("Número de guia inválido. Exemplo: 01/2026")
    numero_seq, ano = int(m.group(1)), int(m.group(2))
    ids = ids_de(ids_raw)
    if not ids:
        return HttpResponseBadRequest("Sem IDs válidos.")

    with transaction.atomic():
        # Lock às distribuições sem outer joins (FKs nullable => LEFT OUTER JOIN => erro em FOR UPDATE)
        dists = list(
            DistribuicaoMaterialInformatico.objects
            .select_for_update(of=("self",))
            .select_related("material")
            .filter(pk__in=ids)
            .order_by("material__tipo", "material__marca", "material__modelo", "material__sn")
        )
        if not dists:
            return HttpResponseBadRequest("Nenhum registo encontrado.")
        pessoa_id = dists[0].pessoa_atribuicao_id
        if not pessoa_id:
            return HttpResponseBadRequest("A distribuição selecionada não tem pessoa associada.")
        if any(d.pessoa_atribuicao_id != pessoa_id for d in dists):
            return HttpResponseBadRequest("Todos os itens têm de ser da mesma pessoa.")

        # Guia: se já existir, só abre a impressão (get_or_create protege de POST duplicado)
        guia, created = GuiaEntrega.objects.get_or_create(
            ano=ano, numero_seq=numero_seq, defaults={"pessoa_id": pessoa_id, "criado_por": request.user},
        )
        if not created and guia.pessoa_id != pessoa_id:
            return HttpResponseBadRequest(f"Esse número de guia já existe neste ano, mas pertence a outra pessoa: {guia.pessoa}.")
        if not created:
            return redirect(reverse("parque_informatico_guia_entrega_imprimir", args=[guia.id]))

        existentes = {
            it.distribuicao_id: it
            for it in GuiaEntregaItem.objects.select_for_update(of=("self",)).select_related("guia").filter(distribuicao_id__in=[d.id for d in dists])
        }
        novos = []
        for d in dists:
            it = existentes.get(d.id)
            if it:
                if not it.guia.arquivado:
                    return HttpResponseBadRequest(f"Este item já está numa guia ativa: {it.guia.numero_formatado}")
                # estava numa guia arquivada: passa para esta guia (não viola o UNIQUE)
                it.guia_id = guia.id
                it.save(update_fields=["guia_id"])
            else:
                novos.append(GuiaEntregaItem(guia=guia, distribuicao_id=d.id))
        if novos:
            GuiaEntregaItem.objects.bulk_create(novos)

    return redirect(reverse("parque_informatico_guia_entrega_imprimir", args=[guia.id]))


@acesso_parque
@require_GET
def parque_informatico_guia_entrega_modal(request, dist_id):
    dist_ref = get_object_or_404(
        DistribuicaoMaterialInformatico.objects.select_related(
            "pessoa_atribuicao", "pessoa_atribuicao__user",
            "pessoa_atribuicao__user__pessoa_vinculada_identificacao",
            "pessoa_atribuicao__user__pessoa_vinculada_colocacao__subunidade",
        ),
        pk=dist_id,
    )
    if not dist_ref.pessoa_atribuicao_id:
        return aviso(request, "Guia de entrega", "Esta distribuição não tem pessoa associada.")
    pessoa = dist_ref.pessoa_atribuicao
    distribuicoes = (
        DistribuicaoMaterialInformatico.objects
        .select_related("material", "local_atribuicao", "pessoa_atribuicao", "guia_item__guia")
        .filter(pessoa_atribuicao=pessoa)
        .order_by("material__tipo", "material__marca", "material__modelo", "material__sn")
    )
    distribuicoes = list(distribuicoes)
    for d in distribuicoes:
        item = getattr(d, "guia_item", None)  # RelatedObjectDoesNotExist é AttributeError
        d.guia_ativa = item.guia if item and not item.guia.arquivado else None
    ano = timezone.localdate().year
    return modal(request, "modals/guia_entrega_modal.html", {
        "pessoa": pessoa,
        "distribuicoes": distribuicoes,
        "numero_pre": f"{_proximo_numero_guia(ano):02d}/{ano}",
        "dist_ref": dist_ref,
    })


def _render_guia(request, guia, itens, template=T + "guia_entrega.html"):
    return render(request, template, {"guia": guia, "pessoa": guia.pessoa, "distribuicoes": [it.distribuicao for it in itens]})


@acesso_parque
def parque_informatico_guia_entrega_imprimir(request, guia_id):
    guia = get_object_or_404(GuiaEntrega.objects.select_related("pessoa", "criado_por"), pk=guia_id)
    itens = (
        GuiaEntregaItem.objects
        .select_related("distribuicao", "distribuicao__material", "distribuicao__local_atribuicao", "distribuicao__pessoa_atribuicao")
        .filter(guia=guia)
        .order_by("distribuicao__material__tipo", "distribuicao__material__marca", "distribuicao__material__modelo", "distribuicao__material__sn")
    )
    return _render_guia(request, guia, itens)


@acesso_parque
@require_GET
def parque_informatico_guia_imprimir(request, guia_id):
    guia = get_object_or_404(GuiaEntrega.objects.select_related("pessoa"), pk=guia_id)
    itens = GuiaEntregaItem.objects.select_related("distribuicao__material", "distribuicao__local_atribuicao").filter(guia=guia).order_by("id")
    return _render_guia(request, guia, itens)


@acesso_parque
def parque_informatico_guia_entrega_imprimir_arquivo(request, guia_id):
    guia = get_object_or_404(GuiaEntrega, pk=guia_id)
    arquivo = get_object_or_404(GuiaEntregaArquivo.objects.select_related("guia"), guia_id=guia.id)
    # "distribuicoes" compatíveis com o template de impressão
    distribuicoes = [
        SimpleNamespace(
            material=SimpleNamespace(tipo=it.tipo or "", marca=it.marca or "", modelo=it.modelo or "", sn=it.sn or "", quantidade=it.qtd or 1),
            observacoes=it.observacoes or "",
        )
        for it in arquivo.itens.all().order_by("id")
    ]
    return render(request, T + "guia_entrega_arquivo.html", {
        "guia": guia,
        "arquivo": arquivo,
        "data_guia": arquivo.data_guia or "",
        "pessoa": arquivo.pessoa_texto or "",
        "local": arquivo.local_texto or "",
        "distribuicoes": distribuicoes,
    })


@acesso_parque
def unidade_gestao_parque_informatico_guias_entrega(request):
    return render(request, T + "guias_entrega.html", {})


@acesso_parque
@require_GET
def parque_informatico_guias_entrega_tabela(request):
    mostrar_todos = request.GET.get("mostrar_todos") in ("1", "true", "True", "yes", "sim")
    qs = GuiaEntrega.objects.select_related("pessoa", *joins_pessoa("pessoa"), "arquivo").prefetch_related("arquivo__itens").order_by("-id")
    if not mostrar_todos:
        qs = qs.filter(arquivado=False)
    guias = list(qs)
    itens_por_guia = {}
    for it in (
        GuiaEntregaItem.objects
        .select_related("guia", "distribuicao__material", "distribuicao__local_atribuicao")
        .filter(guia_id__in=[g.id for g in guias])
        .order_by("id")
    ):
        itens_por_guia.setdefault(it.guia_id, []).append(it)
    html = render_to_string(T + "partials/tabela_guias_entrega.html", {
        "guias": guias, "itens_por_guia": itens_por_guia, "mostrar_todos": mostrar_todos,
    }, request=request)
    return JsonResponse({"html": html})


def _guia_editar_modal(request, guia, form):
    itens = (
        GuiaEntregaItem.objects
        .select_related("distribuicao__material", "distribuicao__local_atribuicao")
        .filter(guia=guia)
        .order_by("distribuicao__material__tipo", "distribuicao__material__marca", "distribuicao__material__modelo", "distribuicao__material__sn")
    )
    # elegíveis: distribuições da pessoa que não estejam numa guia ATIVA
    elegiveis = (
        DistribuicaoMaterialInformatico.objects
        .select_related("material", "local_atribuicao", "guia_item__guia")
        .filter(pessoa_atribuicao=guia.pessoa)
        .exclude(guia_item__guia__arquivado=False)
        .order_by("material__tipo", "material__marca", "material__modelo", "material__sn")
    )
    return modal(request, "modals/guia_editar_form.html", {"form": form, "guia": guia, "itens": itens, "elegiveis": elegiveis})


@acesso_parque
@require_GET
def parque_informatico_guia_editar_modal(request, guia_id):
    guia = get_object_or_404(GuiaEntrega.objects.select_related("pessoa"), pk=guia_id)
    return _guia_editar_modal(request, guia, GuiaEntregaForm(instance=guia))


def _to_int_list(vals: Iterable[str]) -> List[int]:
    return sorted({int(v) for v in vals if str(v).strip().isdigit()})


def _snapshot_criar_arquivo_e_itens(*, guia: GuiaEntrega, pessoa_original, itens: List[GuiaEntregaItem], user):
    """Cria o arquivo (GuiaEntregaArquivo) e as linhas, com tipo/marca/modelo/sn/observações de cada item."""
    local_txt = ""
    data_txt = timezone.now().strftime("%d/%m/%Y")
    if itens:
        d0 = itens[0].distribuicao
        if getattr(d0, "local_atribuicao", None):
            local_txt = str(d0.local_atribuicao)
        if getattr(d0, "data_atribuicao", None):
            data_txt = d0.data_atribuicao.strftime("%d/%m/%Y")

    arquivo = GuiaEntregaArquivo.objects.create(
        guia=guia,
        arquivado_por=user,
        numero_formatado=guia.numero_formatado,
        data_guia=data_txt,
        pessoa_texto=str(pessoa_original),
        local_texto=local_txt or None,
        observacoes=(guia.observacoes or "")[:255] or None,
    )
    GuiaEntregaArquivoItem.objects.bulk_create([
        GuiaEntregaArquivoItem(
            arquivo=arquivo,
            tipo=(it.distribuicao.material.tipo or "").strip(),
            marca=(it.distribuicao.material.marca or "").strip(),
            modelo=(it.distribuicao.material.modelo or "").strip(),
            sn=(it.distribuicao.material.sn or "").strip(),
            qtd=1,
            observacoes=(getattr(it.distribuicao, "observacoes", "") or "")[:255] or None,
        )
        for it in itens
    ])
    return arquivo


@acesso_parque
@require_POST
def parque_informatico_guia_editar(request, guia_id):
    """Editar guia: ao arquivar cria o arquivo (snapshot) e a guia fica bloqueada a partir daí."""
    guia = get_object_or_404(GuiaEntrega.objects.select_related("pessoa"), pk=guia_id)
    pessoa_original = guia.pessoa  # nunca muda
    form = GuiaEntregaForm(request.POST, instance=guia)
    remover_ids = _to_int_list(request.POST.getlist("remover_ids[]") or request.POST.getlist("remover_ids"))
    adicionar_ids = _to_int_list(request.POST.getlist("adicionar_ids[]") or request.POST.getlist("adicionar_ids"))
    eliminar_distribuicao = request.POST.get("eliminar_distribuicao") in ("1", "true", "True", "on", "yes", "sim")

    if not form.is_valid():
        return _guia_editar_modal(request, GuiaEntrega.objects.select_related("pessoa").get(pk=guia_id), form)
    numero_seq, ano = form.parsed_numero()

    def itens_da(g):
        return list(GuiaEntregaItem.objects.select_related("distribuicao__material", "distribuicao__local_atribuicao").filter(guia=g).order_by("id"))

    with transaction.atomic():
        guia = GuiaEntrega.objects.select_for_update().get(pk=guia.pk)
        arquivo_existe = GuiaEntregaArquivo.objects.filter(guia=guia).exists()

        # guia marcada como arquivada, mas ainda sem snapshot
        if guia.arquivado and not arquivo_existe:
            itens = itens_da(guia)
            _snapshot_criar_arquivo_e_itens(guia=guia, pessoa_original=pessoa_original, itens=itens, user=request.user)
            GuiaEntregaItem.objects.filter(guia=guia).delete()  # liberta as distribuições para outra guia
            if eliminar_distribuicao and itens:
                DistribuicaoMaterialInformatico.objects.filter(id__in=[it.distribuicao_id for it in itens]).delete()
            return ok()

        if guia.arquivado and arquivo_existe:
            return erro("Esta guia já está arquivada e não pode ser alterada.")

        if GuiaEntrega.objects.filter(ano=ano, numero_seq=numero_seq).exclude(pk=guia.pk).exists():
            return erro("Esse número de guia já existe nesse ano.")

        guia_tmp = form.save(commit=False)
        guia_tmp.pessoa = pessoa_original
        guia_tmp.numero_seq = numero_seq
        guia_tmp.ano = ano
        guia_tmp.save()
        guia = guia_tmp

        if remover_ids:
            GuiaEntregaItem.objects.filter(guia=guia, distribuicao_id__in=remover_ids).delete()

        if adicionar_ids:
            usados = set(GuiaEntregaItem.objects.filter(distribuicao_id__in=adicionar_ids).values_list("distribuicao_id", flat=True))
            para_add = [i for i in adicionar_ids if i not in usados]
            if para_add:
                dists = DistribuicaoMaterialInformatico.objects.filter(id__in=para_add, pessoa_atribuicao=pessoa_original).select_for_update(of=("self",))
                GuiaEntregaItem.objects.bulk_create([GuiaEntregaItem(guia=guia, distribuicao=d) for d in dists], ignore_conflicts=True)

        if guia.arquivado:
            itens = itens_da(guia)
            _snapshot_criar_arquivo_e_itens(guia=guia, pessoa_original=pessoa_original, itens=itens, user=request.user)
            if eliminar_distribuicao and itens:
                dist_ids = [it.distribuicao_id for it in itens]
                GuiaEntregaItem.objects.filter(guia=guia, distribuicao_id__in=dist_ids).delete()
                DistribuicaoMaterialInformatico.objects.filter(id__in=dist_ids).delete()

    return ok()


@acesso_parque
@require_GET
def parque_informatico_guia_apagar_modal(request, guia_id):
    guia = get_object_or_404(GuiaEntrega.objects.select_related("pessoa"), pk=guia_id)
    return modal(request, "modals/apagar.html", {
        "titulo": "Apagar guia de entrega",
        "pergunta": f"Tem a certeza de que pretende apagar a guia {guia.numero_formatado}?",
        "detalhes": [str(guia.pessoa)],
        "aviso": "Os itens da guia também são apagados; a distribuição do material mantém-se.",
        "action": reverse("parque_informatico_guia_apagar", args=[guia.id]),
    })


@acesso_parque
@require_POST
def parque_informatico_guia_apagar(request, guia_id):
    guia = get_object_or_404(GuiaEntrega, pk=guia_id)
    with transaction.atomic():
        GuiaEntregaItem.objects.filter(guia=guia).delete()
        guia.delete()
    return ok()


# ---------------------------------------------------------------------
# Locais / funções
# ---------------------------------------------------------------------
@login_required(login_url="/login/")
def parque_informatico_locais_index(request):
    return render(request, T + "locais/index.html")


@login_required(login_url="/login/")
@require_GET
def parque_informatico_locais_tabela(request):
    html = render_to_string(T + "locais/partials/tabela.html", {"locais": LocaisAtribuicao.objects.order_by("local")}, request=request)
    return JsonResponse({"ok": True, "html": html})


def _local_form(request, form, obj=None):
    return modal(request, "locais/modals/local_form.html", {
        "form": form,
        "titulo": "Editar local/função" if obj else "Adicionar local/função",
        "action": reverse("parque_informatico_local_editar", args=[obj.pk]) if obj else reverse("parque_informatico_local_adicionar"),
    })


@login_required(login_url="/login/")
@require_GET
def parque_informatico_local_adicionar_modal(request):
    return _local_form(request, LocaisAtribuicaoForm())


@login_required(login_url="/login/")
@require_GET
def parque_informatico_local_editar_modal(request, pk):
    obj = get_object_or_404(LocaisAtribuicao, pk=pk)
    return _local_form(request, LocaisAtribuicaoForm(instance=obj), obj)


@login_required(login_url="/login/")
@require_GET
def parque_informatico_local_apagar_modal(request, pk):
    obj = get_object_or_404(LocaisAtribuicao, pk=pk)
    em_uso = DistribuicaoMaterialInformatico.objects.filter(local_atribuicao=obj).count()
    return modal(request, "modals/apagar.html", {
        "titulo": "Apagar local/função",
        "pergunta": "Tem a certeza de que pretende apagar este local/função?",
        "detalhes": [obj.local],
        "aviso": f"Há {em_uso} distribuição(ões) com este local, que ficam sem local." if em_uso else "",
        "action": reverse("parque_informatico_local_apagar", args=[obj.pk]),
    })


@login_required(login_url="/login/")
@require_POST
def parque_informatico_local_adicionar(request):
    form = LocaisAtribuicaoForm(request.POST)
    if form.is_valid():
        obj = form.save()
        return ok(id=obj.id, text=str(obj))
    return _local_form(request, form)


@login_required(login_url="/login/")
@require_POST
def parque_informatico_local_editar(request, pk):
    obj = get_object_or_404(LocaisAtribuicao, pk=pk)
    form = LocaisAtribuicaoForm(request.POST, instance=obj)
    if form.is_valid():
        obj = form.save()
        return ok(id=obj.id, text=str(obj))
    return _local_form(request, form, obj)


@login_required(login_url="/login/")
@require_POST
def parque_informatico_local_apagar(request, pk):
    get_object_or_404(LocaisAtribuicao, pk=pk).delete()
    return ok()


# ---------------------------------------------------------------------
# Dashboard SCSI
# ---------------------------------------------------------------------
FAIXAS_IDADE = (("< 2 anos", 0, 2), ("2–4 anos", 2, 4), ("4–6 anos", 4, 6), ("6–8 anos", 6, 8), ("≥ 8 anos", 8, None))
SITUACOES_FORA_PARQUE = ("ABATIDO", "DESTRUÍDO")


def _pessoa_curta(p):
    colocacao = getattr(p.user, "pessoa_vinculada_colocacao", None)
    subunidade = getattr(getattr(colocacao, "subunidade", None), "abreviatura_interna", "") or ""
    return p.posto_forma_arma_primeiro_e_ultimo_nome + (f" / {subunidade}" if subunidade else ""), subunidade


def _pessoa_em_alerta(p):
    situacao = getattr(getattr(getattr(p.user, "pessoa_vinculada_identificacao", None), "situacao_atual", None), "situacao_atual", "")
    _, subunidade = _pessoa_curta(p)
    return not subunidade or situacao not in ("Ativo", "Adido")


@acesso_parque
def unidade_gestao_parque_informatico_dashboard(request):
    """Painel da SCSI: estado, idade, distribuição e manutenção do parque informático."""
    from collections import Counter, OrderedDict

    hoje = timezone.localdate()
    materiais = list(_materiais_com_distribuicao())
    parque = [m for m in materiais if m.situacao_atual not in SITUACOES_FORA_PARQUE]

    def idade(m):
        return (hoje - m.data_aumento).days / 365.25 if m.data_aumento else None

    def faixa(anos):
        for i, (_, de, ate) in enumerate(FAIXAS_IDADE):
            if anos >= de and (ate is None or anos < ate):
                return i

    def dist(m):
        return m.dists_ordenadas[0] if m.dists_ordenadas else None

    # --- por tipo (parque ativo)
    por_tipo = OrderedDict()
    for m in parque:
        t = por_tipo.setdefault(m.tipo or "Sem tipo", {"tipo": m.tipo or "Sem tipo", "total": 0, "op": 0, "inop": 0, "distribuido": 0,
                                                         "idades": [], "faixas": [0] * len(FAIXAS_IDADE), "sem_data": 0})
        t["total"] += 1
        t["op" if m.estado == "OP" else "inop"] += 1
        t["distribuido"] += 1 if dist(m) else 0
        anos = idade(m)
        if anos is None:
            t["sem_data"] += 1
        else:
            t["idades"].append(anos)
            t["faixas"][faixa(anos)] += 1
    tipos = sorted(por_tipo.values(), key=lambda t: -t["total"])
    for t in tipos:
        t["idade_media"] = round(sum(t["idades"]) / len(t["idades"]), 1) if t["idades"] else None
        t["antigos"] = t["faixas"][-1]
        t["pct_op"] = round(100 * t["op"] / t["total"]) if t["total"] else 0
        del t["idades"]

    idades = [a for a in (idade(m) for m in parque) if a is not None]
    from .views_unidade_gestao_parque_informatico_manutencao import totais_manutencao
    manutencao = totais_manutencao(hoje)
    distribuidos = [m for m in parque if dist(m)]
    alerta_pessoa = [m for m in distribuidos if dist(m).pessoa_atribuicao_id and _pessoa_em_alerta(dist(m).pessoa_atribuicao)]
    kpis = {
        "total": len(parque),
        "op": sum(1 for m in parque if m.estado == "OP"),
        "inop": sum(1 for m in parque if m.estado == "INOP"),
        "distribuido": len(distribuidos),
        "por_atribuir": sum(1 for m in parque if not dist(m) and m.estado == "OP"),
        "idade_media": round(sum(idades) / len(idades), 1) if idades else None,
        "antigos": sum(1 for a in idades if a >= 8),
        "sem_data": sum(1 for m in parque if not m.data_aumento),
        "fora": len(materiais) - len(parque),
        "tickets_abertos": TicketInformatica.objects.filter(estado__in=TicketInformatica.ESTADOS_ABERTOS).count(),
        "tickets_novos": TicketInformatica.objects.filter(estado="NOVO").count(),
        "manut_planos": manutencao["planos"],
        "manut_materiais": manutencao["materiais_com_plano"],
        "manut_a_vencer": manutencao["a_vencer"],
        "manut_atrasadas": manutencao["atraso"],
        "guias_ativas": GuiaEntrega.objects.filter(arquivado=False).count(),
        "em_falta": sum(1 for m in distribuidos if dist(m).em_falta),
        "alerta_pessoa": len(alerta_pessoa),
    }
    kpis["pct_op"] = round(100 * kpis["op"] / kpis["total"]) if kpis["total"] else 0

    # --- situação atual (todo o material, pela ordem das escolhas)
    cont_sit = Counter(m.situacao_atual or "Sem situação" for m in materiais)
    situacoes = [(s, cont_sit[s]) for s, _ in MaterialInformatico.SITUACAO_ATUAL_PI if cont_sit[s]]
    if cont_sit["Sem situação"]:
        situacoes.append(("Sem situação", cont_sit["Sem situação"]))

    # --- aumentos por ano (parque ativo)
    cont_ano = Counter(m.data_aumento.year for m in parque if m.data_aumento)
    anos_aumento = list(range(min(cont_ano), hoje.year + 1)) if cont_ano else []

    # --- distribuição por subunidade
    cont_sub = Counter()
    for m in distribuidos:
        p = dist(m).pessoa_atribuicao
        cont_sub[(_pessoa_curta(p)[1] or "Sem subunidade") if p else "Só local"] += 1
    subunidades = cont_sub.most_common(10)

    # --- modelos mais comuns
    cont_mod = Counter(" ".join(x for x in [m.tipo, m.marca, m.modelo if m.modelo != "None" else ""] if x) for m in parque)
    modelos = cont_mod.most_common(8)

    # --- manutenção nos últimos 12 meses
    meses = []
    ano, mes = hoje.year, hoje.month
    for _ in range(12):
        meses.insert(0, (ano, mes))
        ano, mes = (ano - 1, 12) if mes == 1 else (ano, mes - 1)
    desde = date(meses[0][0], meses[0][1], 1)
    intervencoes = IntervencaoMaterialInformatico.objects.filter(data__gte=desde).values_list("data", "plano_id")
    execucoes = Counter((d.year, d.month) for d, plano in intervencoes if plano)
    inopinadas = Counter((d.year, d.month) for d, plano in intervencoes if not plano)
    NOMES_MES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]

    graficos = {
        "idade": {
            "tipos": [t["tipo"] for t in tipos],
            "faixas": [f[0] for f in FAIXAS_IDADE] + ["Sem data"],
            "series": [[t["faixas"][i] for t in tipos] for i in range(len(FAIXAS_IDADE))] + [[t["sem_data"] for t in tipos]],
        },
        "situacao": {"labels": [s for s, _ in situacoes], "valores": [n for _, n in situacoes]},
        "aumentos": {"anos": [str(a) for a in anos_aumento], "valores": [cont_ano.get(a, 0) for a in anos_aumento]},
        "subunidades": {"labels": [s for s, _ in subunidades], "valores": [n for _, n in subunidades]},
        "modelos": {"labels": [s for s, _ in modelos], "valores": [n for _, n in modelos]},
        "manutencao": {
            "meses": [f"{NOMES_MES[m - 1]} {str(a)[2:]}" for a, m in meses],
            "execucoes": [execucoes.get(k, 0) for k in meses],
            "inopinadas": [inopinadas.get(k, 0) for k in meses],
        },
    }

    # --- listas de atenção
    vigiar = list(
        PlanoManutencaoMaterialInformatico.objects.select_related("material")
        .filter(ativo=True, data_proxima__lte=hoje + timedelta(days=PlanoManutencaoMaterialInformatico.DIAS_A_VENCER))
        .order_by("data_proxima")[:12]
    )
    antigos = sorted(((m, idade(m)) for m in parque if m.estado == "OP" and (idade(m) or 0) >= 8), key=lambda x: -x[1])[:10]
    inop = [m for m in parque if m.estado == "INOP"][:10]
    em_falta = [m for m in distribuidos if dist(m).em_falta][:10]

    return render(request, T + "dashboard.html", {
        "kpis": kpis, "tipos": tipos, "faixas": [f[0] for f in FAIXAS_IDADE], "graficos": graficos, "hoje": hoje,
        "vigiar": vigiar, "antigos": antigos, "inop": inop, "em_falta": em_falta,
        "alerta_pessoa": [(m, _pessoa_curta(dist(m).pessoa_atribuicao)[0]) for m in alerta_pessoa[:10]],
    })
