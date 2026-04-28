from __future__ import annotations

from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.views.decorators.http import require_GET, require_POST
from django.http import HttpResponse
from django.utils import timezone
import openpyxl
from openpyxl.styles import Font, Alignment
from openpyxl.utils import get_column_letter
from django.db.models import Case, When

from ..decorators import admin_gestao_parque_informatico
from ..models import MaterialInformatico
from ..forms import MaterialInformaticoForm


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url='/acesso_negado/')
def unidade_gestao_parque_informatico(request):
    # Só serve para renderizar a página base; a tabela vem por AJAX
    return render(request, "unidade/gestao_parque_informatico/index.html", {})


def _get_queryset_material(request):
    """
    Por defeito: só OP.
    Se vier ?mostrar_todos=1 => mostra tudo.
    """
    mostrar_todos = request.GET.get("mostrar_todos") == "1"
    qs = MaterialInformatico.objects.all().order_by("tipo", "marca", "modelo", "sn")

    if not mostrar_todos:
        qs = qs.filter(estado="OP")

    return qs, mostrar_todos


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url="/acesso_negado/")
@require_GET
def parque_informatico_material_tabela(request):
    """
    Devolve a tabela do material informático (AJAX).
    Por defeito só mostra estado="OP". Se ?mostrar_todos=1 mostra tudo.
    Inclui o último registo de distribuição em prefetch para conseguires:
      - saber se está distribuído
      - tooltip com identificação completa (PessoaVinculada.__str__)
    """
    mostrar_todos = request.GET.get("mostrar_todos") in ("1", "true", "True", "yes", "sim")

    qs_dist = (
        DistribuicaoMaterialInformatico.objects
        .select_related(
            "pessoa_atribuicao",
            "pessoa_atribuicao__user",
            "pessoa_atribuicao__user__pessoa_vinculada_identificacao",
            "pessoa_atribuicao__user__pessoa_vinculada_colocacao__subunidade",
            "local_atribuicao",
        )
        .order_by("-data_atribuicao", "-pk")
    )

    materiais = (
        MaterialInformatico.objects
        .all()
        .prefetch_related(
            Prefetch(
                "distribuicaomaterialinformatico_set",
                queryset=qs_dist,
                to_attr="dists_ordenadas",
            )
        )
        .order_by("tipo", "marca", "modelo", "sn")
    )

    if not mostrar_todos:
        materiais = materiais.filter(estado="OP")

    html = render_to_string(
        "unidade/gestao_parque_informatico/partials/tabela_material.html",
        {"materiais": materiais},
        request=request
    )
    return JsonResponse({"html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url='/acesso_negado/')
@require_GET
def parque_informatico_material_criar_modal(request):
    form = MaterialInformaticoForm()
    html_form = render_to_string(
        "unidade/gestao_parque_informatico/modals/material_form.html",
        {"form": form, "titulo": "Adicionar Material", "btn_texto": "Guardar"},
        request=request
    )
    return JsonResponse({"html_form": html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url='/acesso_negado/')
@require_POST
def parque_informatico_material_criar(request):
    form = MaterialInformaticoForm(request.POST)
    if form.is_valid():
        form.save()
        return JsonResponse({"ok": True})

    html_form = render_to_string(
        "unidade/gestao_parque_informatico/modals/material_form.html",
        {"form": form, "titulo": "Adicionar Material", "btn_texto": "Guardar"},
        request=request
    )
    return JsonResponse({"ok": False, "html_form": html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url='/acesso_negado/')
@require_GET
def parque_informatico_material_editar_modal(request, pk):
    obj = get_object_or_404(MaterialInformatico, pk=pk)
    form = MaterialInformaticoForm(instance=obj)

    html_form = render_to_string(
        "unidade/gestao_parque_informatico/modals/material_form.html",
        {"form": form, "titulo": "Editar Material", "btn_texto": "Guardar Alterações", "pk": obj.pk},
        request=request
    )
    return JsonResponse({"html_form": html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url='/acesso_negado/')
@require_POST
def parque_informatico_material_editar(request, pk):
    obj = get_object_or_404(MaterialInformatico, pk=pk)
    form = MaterialInformaticoForm(request.POST, instance=obj)

    if form.is_valid():
        form.save()
        return JsonResponse({"ok": True})

    html_form = render_to_string(
        "unidade/gestao_parque_informatico/modals/material_form.html",
        {"form": form, "titulo": "Editar Material", "btn_texto": "Guardar Alterações", "pk": obj.pk},
        request=request
    )
    return JsonResponse({"ok": False, "html_form": html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url='/acesso_negado/')
@require_GET
def parque_informatico_material_apagar_modal(request, pk):
    obj = get_object_or_404(MaterialInformatico, pk=pk)

    html_form = render_to_string(
        "unidade/gestao_parque_informatico/modals/material_delete_confirm.html",
        {"obj": obj},
        request=request
    )
    return JsonResponse({"html_form": html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url='/acesso_negado/')
@require_POST
def parque_informatico_material_apagar(request, pk):
    obj = get_object_or_404(MaterialInformatico, pk=pk)
    obj.delete()
    return JsonResponse({"ok": True})


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url='/acesso_negado/')
@require_POST
def parque_informatico_material_exportar_excel(request):
    ids_str = (request.POST.get("ids") or "").strip()
    if not ids_str:
        return HttpResponseBadRequest("Sem IDs para exportar.")

    try:
        ids = [int(x) for x in ids_str.split(",") if x.strip().isdigit()]
    except ValueError:
        return HttpResponseBadRequest("IDs inválidos.")

    if not ids:
        return HttpResponseBadRequest("Sem IDs válidos para exportar.")

    # Preservar a ordem exata enviada pelo front-end
    preserved_order = Case(*[When(pk=pk, then=pos) for pos, pk in enumerate(ids)])
    qs = MaterialInformatico.objects.filter(pk__in=ids).order_by(preserved_order)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Parque Informático"

    headers = [
        "Tipo",
        "Estado",
        "Situação Atual",
        "Marca/Modelo",
        "S/N",
        "Carga",
        "Data de Aumento",
        "N.º da Proposta de Abate",
        "Data da Proposta de Abate",
        "Observações",
    ]
    ws.append(headers)

    header_font = Font(bold=True)
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.font = header_font
        cell.alignment = Alignment(vertical="top", wrap_text=True)

    def fmt_date(d):
        return d.strftime("%d/%m/%Y") if d else ""

    for m in qs:
        marca_modelo = (m.marca or "")
        if m.modelo:
            marca_modelo = f"{marca_modelo} / {m.modelo}".strip(" /")

        ws.append([
            m.tipo or "",
            m.estado or "",
            m.situacao_atual or "",
            marca_modelo,
            m.sn or "",
            "Sim" if m.carga else "Não",
            fmt_date(m.data_aumento),
            m.nr_proposta_abate or "",
            fmt_date(m.data_proposta_abate),
            m.observacoes or "",
        ])

    # Ajustar largura aproximada das colunas
    for col in range(1, len(headers) + 1):
        max_len = 0
        for row in range(1, ws.max_row + 1):
            val = ws.cell(row=row, column=col).value
            val_str = str(val) if val is not None else ""
            if len(val_str) > max_len:
                max_len = len(val_str)
        ws.column_dimensions[get_column_letter(col)].width = min(max_len + 2, 45)

    # Response download
    now = timezone.now().strftime("%Y%m%d_%H%M")
    filename = f"parque_informatico_{now}.xlsx"

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = f'attachment; filename="{filename}"'

    wb.save(response)
    return response


from django.db.models import Prefetch
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.views.decorators.http import require_GET, require_POST
from django.utils import timezone
from django.db import transaction
from django.db.models import OuterRef, Subquery
from ..decorators import admin_gestao_parque_informatico
from ..models import MaterialInformatico, DistribuicaoMaterialInformatico
from ..forms import DistribuicaoMaterialInformaticoForm


def _ident_material(m):
    marca_modelo = ""
    if m.marca and m.modelo:
        marca_modelo = f"{m.marca} / {m.modelo}"
    elif m.marca:
        marca_modelo = m.marca
    elif m.modelo:
        marca_modelo = m.modelo

    sn = m.sn or ""
    tipo = m.tipo or ""
    return f"{tipo} — {marca_modelo} — S/N: {sn}".strip(" —")


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url='/acesso_negado/')
def unidade_gestao_parque_informatico_distribuicao(request):
    return render(request, "unidade/gestao_parque_informatico/distribuicao.html", {})


def _materiais_com_ultima_atribuicao():
    ult = DistribuicaoMaterialInformatico.objects.filter(
        material=OuterRef("pk")
    ).order_by("-data_atribuicao", "-pk")

    qs = (
        MaterialInformatico.objects.all()
        .annotate(
            ultima_dist_id=Subquery(ult.values("id")[:1]),  # ✅ IMPORTANTE
            ultima_pessoa_nome=Subquery(ult.values("pessoa_atribuicao__nome")[:1]),
            ultima_local_nome=Subquery(ult.values("local_atribuicao__local")[:1]),
            ultima_data=Subquery(ult.values("data_atribuicao")[:1]),
            ultima_guia=Subquery(ult.values("guia_entrega")[:1]),
            ultima_obs=Subquery(ult.values("observacoes")[:1]),
        )
        .order_by("tipo", "marca", "modelo", "sn")
    )
    return qs


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url='/acesso_negado/')
@require_GET
def parque_informatico_distribuicao_tabela(request):
    qs_dist = (
        DistribuicaoMaterialInformatico.objects
        .select_related(
            "pessoa_atribuicao",
            "pessoa_atribuicao__user",
            "pessoa_atribuicao__user__pessoa_vinculada_identificacao",
            "pessoa_atribuicao__user__pessoa_vinculada_colocacao__subunidade",
            "local_atribuicao",
        )
        .select_related("guia_item__guia")  # ✅ para coluna GUIA
        .order_by("-data_atribuicao", "-pk")
    )

    materiais = (
        MaterialInformatico.objects
        .all()
        .prefetch_related(
            Prefetch(
                "distribuicaomaterialinformatico_set",
                queryset=qs_dist,
                to_attr="dists_ordenadas",
            )
        )
        .order_by("tipo", "marca", "modelo", "sn")
    )

    html = render_to_string(
        "unidade/gestao_parque_informatico/partials/tabela_distribuicao.html",
        {"materiais": materiais},
        request=request
    )
    return JsonResponse({"html": html})


def _material_ja_atribuido(material_id: int) -> bool:
    return DistribuicaoMaterialInformatico.objects.filter(material_id=material_id).exists()


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url='/acesso_negado/')
@require_GET
def parque_informatico_distribuicao_editar_modal(request, dist_id):
    dist = get_object_or_404(DistribuicaoMaterialInformatico, pk=dist_id)

    form = DistribuicaoMaterialInformaticoForm(instance=dist)
    html_form = render_to_string(
        "unidade/gestao_parque_informatico/modals/distribuicao_form.html",
        {
            "form": form,
            "dist_id": dist_id,
            "titulo": "Editar Distribuição",
            "btn_texto": "Guardar",
            "ident_itens": [str(dist.material)],  # ✅ identificação por baixo
        },
        request=request
    )
    return JsonResponse({"html_form": html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url='/acesso_negado/')
@require_POST
def parque_informatico_distribuicao_editar(request, dist_id):
    dist = get_object_or_404(DistribuicaoMaterialInformatico, pk=dist_id)

    form = DistribuicaoMaterialInformaticoForm(request.POST, instance=dist)
    if form.is_valid():
        form.save()
        return JsonResponse({"ok": True})

    html_form = render_to_string(
        "unidade/gestao_parque_informatico/modals/distribuicao_form.html",
        {
            "form": form,
            "dist_id": dist_id,
            "titulo": "Editar Distribuição",
            "btn_texto": "Guardar",
            "ident_itens": [str(dist.material)],
        },
        request=request
    )
    return JsonResponse({"ok": False, "html_form": html_form})



from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required, user_passes_test
from ..decorators import admin_gestao_parque_informatico


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url='/acesso_negado/')
@require_POST
def parque_informatico_distribuicao_apagar(request, dist_id):
    dist = get_object_or_404(DistribuicaoMaterialInformatico, pk=dist_id)

    with transaction.atomic():
        itens = (
            GuiaEntregaItem.objects
            .select_related("guia")
            .select_for_update()
            .filter(distribuicao=dist)
        )

        item_ativo = next((it for it in itens if it.guia and not it.guia.arquivado), None)
        if item_ativo:
            payload = {
                "ok": False,
                "erro": f"Não é possível apagar: esta distribuição está associada a uma guia ATIVA ({item_ativo.guia.numero_formatado}). "
                        f"Remove primeiro o item da guia ou arquiva a guia."
            }

            # fallback (não-AJAX): volta para a página
            if request.headers.get("x-requested-with") != "XMLHttpRequest":
                return redirect(reverse("unidade_gestao_parque_informatico_distribuicao"))

            return JsonResponse(payload, status=200)

        # só itens em guias arquivadas -> apagar itens e depois apagar dist
        if itens.exists():
            itens.delete()

        dist.delete()

    # ✅ fallback (não-AJAX): volta para a página, sem JSON
    if request.headers.get("x-requested-with") != "XMLHttpRequest":
        return redirect(reverse("unidade_gestao_parque_informatico_distribuicao"))

    return JsonResponse({"ok": True}, status=200)


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url='/acesso_negado/')
@require_GET
def parque_informatico_distribuicao_apagar_modal(request, dist_id):
    dist = get_object_or_404(DistribuicaoMaterialInformatico, pk=dist_id)

    # guia ativa que bloqueia
    item_ativo = (
        GuiaEntregaItem.objects
        .select_related("guia")
        .filter(distribuicao=dist, guia__arquivado=False)
        .order_by("-id")
        .first()
    )

    html_form = render_to_string(
        "unidade/gestao_parque_informatico/modals/distribuicao_apagar.html",
        {
            "dist_id": dist_id,
            "ident_itens": [str(dist.material)],
            "bloqueado_por_guia": bool(item_ativo),
            "guia": item_ativo.guia if item_ativo else None,
        },
        request=request
    )
    return JsonResponse({"html_form": html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url='/acesso_negado/')
@require_GET
def parque_informatico_atribuir_modal(request, material_id):
    material = get_object_or_404(MaterialInformatico, pk=material_id)

    if DistribuicaoMaterialInformatico.objects.filter(material_id=material_id).exists():
        html_form = render_to_string(
            "unidade/gestao_parque_informatico/modals/erro_simples.html",
            {"titulo": "Atribuição", "mensagem": "Este material já se encontra atribuído."},
            request=request
        )
        return JsonResponse({"html_form": html_form})

    form = DistribuicaoMaterialInformaticoForm(initial={"data_atribuicao": timezone.now().date()})
    html_form = render_to_string(
        "unidade/gestao_parque_informatico/modals/atribuir_form.html",
        {
            "form": form,
            "material_id": material_id,
            "titulo": "Atribuir material",
            "btn_texto": "Atribuir",
            "ident_itens": [_ident_material(material)],  # ✅ lista com 1 item
        },
        request=request
    )
    return JsonResponse({"html_form": html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url='/acesso_negado/')
@require_POST
def parque_informatico_atribuir(request, material_id):
    material = get_object_or_404(MaterialInformatico, pk=material_id)

    if _material_ja_atribuido(material_id):
        return JsonResponse({"ok": False, "erro": "Este material já se encontra atribuído."})

    form = DistribuicaoMaterialInformaticoForm(request.POST)
    if form.is_valid():
        dist = form.save(commit=False)
        dist.material = material
        dist.save()
        return JsonResponse({"ok": True})

    # ✅ manter sempre a identificação no fundo do modal
    ident_itens = [_ident_material(material)]

    html_form = render_to_string(
        "unidade/gestao_parque_informatico/modals/atribuir_form.html",
        {
            "form": form,
            "material_id": material_id,
            "titulo": "Atribuir material",
            "btn_texto": "Atribuir",
            "ident_itens": ident_itens,
        },
        request=request
    )
    return JsonResponse({"ok": False, "html_form": html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url='/acesso_negado/')
@require_GET
def parque_informatico_atribuir_varios_modal(request):
    ids_str = (request.GET.get("ids") or "").strip()
    ids = [int(x) for x in ids_str.split(",") if x.strip().isdigit()]
    if not ids:
        html_form = render_to_string(
            "unidade/gestao_parque_informatico/modals/erro_simples.html",
            {"titulo": "Atribuir vários", "mensagem": "Não foram selecionados materiais."},
            request=request
        )
        return JsonResponse({"html_form": html_form})

    ja = set(DistribuicaoMaterialInformatico.objects.filter(material_id__in=ids).values_list("material_id", flat=True))
    ids_validos = [i for i in ids if i not in ja]
    if not ids_validos:
        html_form = render_to_string(
            "unidade/gestao_parque_informatico/modals/erro_simples.html",
            {"titulo": "Atribuir vários", "mensagem": "Os materiais selecionados já estão atribuídos."},
            request=request
        )
        return JsonResponse({"html_form": html_form})

    materiais = list(MaterialInformatico.objects.filter(pk__in=ids_validos))
    ident_itens = [_ident_material(m) for m in materiais]

    form = DistribuicaoMaterialInformaticoForm(initial={"data_atribuicao": timezone.now().date()})
    html_form = render_to_string(
        "unidade/gestao_parque_informatico/modals/atribuir_varios_form.html",
        {
            "form": form,
            "ids": ",".join(str(x) for x in ids_validos),
            "qtd": len(ids_validos),
            "ident_itens": ident_itens,  # ✅ lista
        },
        request=request
    )
    return JsonResponse({"html_form": html_form})


from django.http import JsonResponse
from django.template.loader import render_to_string
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction

from ..models import MaterialInformatico, DistribuicaoMaterialInformatico
from ..forms import DistribuicaoMaterialInformaticoForm
from ..decorators import admin_gestao_parque_informatico


def _parse_ids_from_post(request):
    """
    Aceita:
      - ids="1,2,3"
      - ids="1" repetido
      - ids[]=1&ids[]=2
      - ids=1&ids=2
    """
    # 1) lista (ids ou ids[])
    ids_list = request.POST.getlist("ids") or request.POST.getlist("ids[]")
    if ids_list:
        out = []
        for v in ids_list:
            if not v:
                continue
            # pode vir "1,2,3" dentro da lista
            for piece in str(v).split(","):
                piece = piece.strip()
                if piece.isdigit():
                    out.append(int(piece))
        return sorted(set(out))

    # 2) string única "1,2,3"
    ids_str = (request.POST.get("ids") or request.POST.get("ids[]") or "").strip()
    if not ids_str:
        return []

    out = []
    for piece in ids_str.split(","):
        piece = piece.strip()
        if piece.isdigit():
            out.append(int(piece))
    return sorted(set(out))


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url="/acesso_negado/")
@require_POST
def parque_informatico_atribuir_varios(request):
    ids = _parse_ids_from_post(request)

    if not ids:
        return JsonResponse({"ok": False, "erro": "Não foram recebidos IDs (campo 'ids')."}, status=400)

    form = DistribuicaoMaterialInformaticoForm(request.POST)

    if not form.is_valid():
        materiais = MaterialInformatico.objects.filter(pk__in=ids).order_by("tipo", "marca", "modelo", "sn")
        ident_itens = [_ident_material(m) for m in materiais]

        html_form = render_to_string(
            "unidade/gestao_parque_informatico/modals/atribuir_varios_form.html",
            {
                "form": form,
                "qtd": len(ids),
                "ids": ",".join(map(str, ids)),
                "ident_itens": ident_itens,
            },
            request=request
        )
        return JsonResponse({"ok": False, "html_form": html_form}, status=200)

    # ✅ criar 1 distribuição por material (assumindo que só pode existir 1 ativa por material)
    pessoa = form.cleaned_data.get("pessoa_atribuicao")
    local = form.cleaned_data.get("local_atribuicao")
    data_atr = form.cleaned_data.get("data_atribuicao")
    em_falta = form.cleaned_data.get("em_falta")
    observacoes = form.cleaned_data.get("observacoes")
    guia_entrega = form.cleaned_data.get("guia_entrega")  # se existir no form/model

    with transaction.atomic():
        materiais = MaterialInformatico.objects.select_for_update().filter(pk__in=ids)

        for m in materiais:
            # se quiseres impedir atribuir se já tem distribuição:
            if DistribuicaoMaterialInformatico.objects.filter(material=m).exists():
                # ignora ou dá erro — escolhe o comportamento
                continue

            DistribuicaoMaterialInformatico.objects.create(
                material=m,
                pessoa_atribuicao=pessoa,
                local_atribuicao=local,
                data_atribuicao=data_atr,
                em_falta=em_falta,
                observacoes=observacoes,
            )

    return JsonResponse({"ok": True}, status=200)


import re
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.decorators.http import require_POST

from ..decorators import admin_gestao_parque_informatico

_NUM_RE = re.compile(r"^\s*(\d{1,3})\s*/\s*(\d{4})\s*$")


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url="/acesso_negado/")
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

    numero_seq = int(m.group(1))
    ano = int(m.group(2))

    try:
        ids = [int(x) for x in ids_raw.split(",") if x.strip()]
    except ValueError:
        return HttpResponseBadRequest("IDs inválidos.")

    if not ids:
        return HttpResponseBadRequest("Sem IDs válidos.")

    with transaction.atomic():
        # ------------------------------------------------------------
        # 1) Lock às distribuições (SEM outer joins)
        #    - Não usar select_related("pessoa_atribuicao", "local_atribuicao")
        #      porque FKs nullable => LEFT OUTER JOIN => erro em FOR UPDATE.
        # ------------------------------------------------------------
        dists = list(
            DistribuicaoMaterialInformatico.objects
            .select_for_update(of=("self",))
            .select_related("material")  # material costuma ser NOT NULL => join seguro
            .filter(pk__in=ids)
            .order_by(
                "material__tipo",
                "material__marca",
                "material__modelo",
                "material__sn",
            )
        )

        if not dists:
            return HttpResponseBadRequest("Nenhum registo encontrado.")

        # pessoa (sem joins)
        pessoa_id = dists[0].pessoa_atribuicao_id
        if not pessoa_id:
            return HttpResponseBadRequest("A distribuição selecionada não tem pessoa associada.")

        if any(d.pessoa_atribuicao_id != pessoa_id for d in dists):
            return HttpResponseBadRequest("Todos os itens têm de ser da mesma pessoa.")

        # ------------------------------------------------------------
        # 2) Guia: se existir, abrir impressão (não devolve erro)
        #    get_or_create também protege de POST duplicado
        # ------------------------------------------------------------
        guia, created = GuiaEntrega.objects.get_or_create(
            ano=ano,
            numero_seq=numero_seq,
            defaults={
                "pessoa_id": pessoa_id,
                "criado_por": request.user,
            }
        )

        # Se já existia mas era de outra pessoa, não imprimimos “errado”
        if not created and guia.pessoa_id != pessoa_id:
            return HttpResponseBadRequest(
                f"Esse número de guia já existe neste ano, mas pertence a outra pessoa: {guia.pessoa}."
            )

        # Se já existia, só abre a impressão (não volta a mexer nos itens)
        if not created:
            return redirect(reverse("parque_informatico_guia_entrega_imprimir", args=[guia.id]))

        # ------------------------------------------------------------
        # 3) Itens existentes por distribuicao (bloquear linhas do item)
        #    Aqui select_related('guia') é OK (FK não-null => INNER JOIN)
        # ------------------------------------------------------------
        dist_ids = [d.id for d in dists]

        existing_items = {
            it.distribuicao_id: it
            for it in (
                GuiaEntregaItem.objects
                .select_for_update(of=("self",))
                .select_related("guia")
                .filter(distribuicao_id__in=dist_ids)
            )
        }

        novos = []

        for d in dists:
            it = existing_items.get(d.id)

            if it:
                # Já está numa guia ATIVA => não pode entrar noutra
                if not it.guia.arquivado:
                    return HttpResponseBadRequest(
                        f"Este item já está numa guia ativa: {it.guia.numero_formatado}"
                    )

                # Está numa guia ARQUIVADA => “mover” o item para esta nova guia
                # (não cria novo, não viola UNIQUE)
                it.guia_id = guia.id
                it.save(update_fields=["guia_id"])
            else:
                novos.append(GuiaEntregaItem(guia=guia, distribuicao_id=d.id))

        if novos:
            GuiaEntregaItem.objects.bulk_create(novos)

    return redirect(reverse("parque_informatico_guia_entrega_imprimir", args=[guia.id]))


from django.db.models import Max


def _proximo_numero_guia(ano: int) -> int:
    maior = GuiaEntrega.objects.filter(ano=ano).aggregate(m=Max("numero_seq"))["m"] or 0
    return maior + 1


from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from django.template.loader import render_to_string
from django.views.decorators.http import require_GET
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils import timezone

from ..decorators import admin_gestao_parque_informatico
from ..models import DistribuicaoMaterialInformatico, GuiaEntrega


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url="/acesso_negado/")
@require_GET
def parque_informatico_guia_entrega_modal(request, dist_id):
    dist_ref = get_object_or_404(
        DistribuicaoMaterialInformatico.objects.select_related(
            "pessoa_atribuicao",
            "pessoa_atribuicao__user",
            "pessoa_atribuicao__user__pessoa_vinculada_identificacao",
            "pessoa_atribuicao__user__pessoa_vinculada_colocacao__subunidade",
        ),
        pk=dist_id,
    )

    if not dist_ref.pessoa_atribuicao_id:
        return JsonResponse({"erro": "Esta distribuição não tem pessoa associada."}, status=400)

    pessoa = dist_ref.pessoa_atribuicao

    # Todas as distribuições dessa pessoa (material atribuído)
    distribuicoes = (
        DistribuicaoMaterialInformatico.objects
        .select_related("material", "local_atribuicao", "pessoa_atribuicao", "guia_item__guia")
        .filter(pessoa_atribuicao=pessoa)
        .order_by("material__tipo", "material__marca", "material__modelo", "material__sn")
    )

    ano = timezone.now().year
    prox = _proximo_numero_guia(ano)
    numero_pre = f"{prox:02d}/{ano}"

    html_form = render_to_string(
        "unidade/gestao_parque_informatico/modals/guia_entrega_modal.html",
        {
            "pessoa": pessoa,
            "distribuicoes": distribuicoes,
            "numero_pre": numero_pre,
        },
        request=request,
    )
    return JsonResponse({"html_form": html_form})


import re
from django.db import transaction
from django.http import HttpResponseBadRequest
from django.shortcuts import render
from django.views.decorators.http import require_POST
from django.shortcuts import redirect
from django.urls import reverse
from ..models import GuiaEntrega, GuiaEntregaItem, DistribuicaoMaterialInformatico
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404, render
from ..decorators import admin_gestao_parque_informatico
from ..models import GuiaEntrega, GuiaEntregaItem

_NUM_RE = re.compile(r"^\s*(\d{1,3})\s*/\s*(\d{4})\s*$")


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url="/acesso_negado/")
def parque_informatico_guia_entrega_imprimir(request, guia_id):
    guia = get_object_or_404(
        GuiaEntrega.objects.select_related(
            "pessoa",
            "criado_por",
        ),
        pk=guia_id,
    )

    itens = (
        GuiaEntregaItem.objects
        .select_related(
            "distribuicao",
            "distribuicao__material",
            "distribuicao__local_atribuicao",
            "distribuicao__pessoa_atribuicao",
        )
        .filter(guia=guia)
        .order_by(
            "distribuicao__material__tipo",
            "distribuicao__material__marca",
            "distribuicao__material__modelo",
            "distribuicao__material__sn",
        )
    )

    distribuicoes = [it.distribuicao for it in itens]

    return render(
        request,
        "unidade/gestao_parque_informatico/guia_entrega.html",
        {
            "guia": guia,
            "pessoa": guia.pessoa,
            "distribuicoes": distribuicoes,
        },
    )


from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.views.decorators.http import require_GET, require_POST

from ..models import LocaisAtribuicao
from ..forms import LocaisAtribuicaoForm


@login_required(login_url="/login/")
def parque_informatico_locais_index(request):
    # página normal (abre em separador novo)
    return render(request, "unidade/gestao_parque_informatico/locais/index.html")


@login_required(login_url="/login/")
@require_GET
def parque_informatico_locais_tabela(request):
    locais = LocaisAtribuicao.objects.all().order_by("local")
    html = render_to_string(
        "unidade/gestao_parque_informatico/locais/partials/tabela.html",
        {"locais": locais},
        request=request
    )
    return JsonResponse({"ok": True, "html": html})


# ---------------- MODAIS (GET) ----------------

@login_required(login_url="/login/")
@require_GET
def parque_informatico_local_adicionar_modal(request):
    form = LocaisAtribuicaoForm()
    html_form = render_to_string(
        "unidade/gestao_parque_informatico/locais/modals/adicionar.html",
        {"form": form},
        request=request
    )
    return JsonResponse({"ok": True, "html_form": html_form})


@login_required(login_url="/login/")
@require_GET
def parque_informatico_local_editar_modal(request, pk):
    obj = get_object_or_404(LocaisAtribuicao, pk=pk)
    form = LocaisAtribuicaoForm(instance=obj)
    html_form = render_to_string(
        "unidade/gestao_parque_informatico/locais/modals/editar.html",
        {"form": form, "obj": obj},
        request=request
    )
    return JsonResponse({"ok": True, "html_form": html_form})


@login_required(login_url="/login/")
@require_GET
def parque_informatico_local_apagar_modal(request, pk):
    obj = get_object_or_404(LocaisAtribuicao, pk=pk)
    html_form = render_to_string(
        "unidade/gestao_parque_informatico/locais/modals/apagar.html",
        {"obj": obj},
        request=request
    )
    return JsonResponse({"ok": True, "html_form": html_form})


# ---------------- AÇÕES (POST) ----------------

@login_required(login_url="/login/")
@require_POST
def parque_informatico_local_adicionar(request):
    form = LocaisAtribuicaoForm(request.POST)
    if form.is_valid():
        obj = form.save()
        return JsonResponse({"ok": True, "id": obj.id, "text": str(obj)})
    html_form = render_to_string(
        "unidade/gestao_parque_informatico/locais/modals/adicionar.html",
        {"form": form},
        request=request
    )
    return JsonResponse({"ok": False, "html_form": html_form})


@login_required(login_url="/login/")
@require_POST
def parque_informatico_local_editar(request, pk):
    obj = get_object_or_404(LocaisAtribuicao, pk=pk)
    form = LocaisAtribuicaoForm(request.POST, instance=obj)
    if form.is_valid():
        obj = form.save()
        return JsonResponse({"ok": True, "id": obj.id, "text": str(obj)})
    html_form = render_to_string(
        "unidade/gestao_parque_informatico/locais/modals/editar.html",
        {"form": form, "obj": obj},
        request=request
    )
    return JsonResponse({"ok": False, "html_form": html_form})


@login_required(login_url="/login/")
@require_POST
def parque_informatico_local_apagar(request, pk):
    obj = get_object_or_404(LocaisAtribuicao, pk=pk)
    obj.delete()
    return JsonResponse({"ok": True})


from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.http import JsonResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.views.decorators.http import require_GET, require_POST

from ..decorators import admin_gestao_parque_informatico
from ..models import GuiaEntrega, GuiaEntregaItem, DistribuicaoMaterialInformatico
from ..forms import GuiaEntregaForm


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url="/acesso_negado/")
def unidade_gestao_parque_informatico_guias_entrega(request):
    return render(request, "unidade/gestao_parque_informatico/guias_entrega.html", {})


from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse
from django.template.loader import render_to_string
from django.views.decorators.http import require_GET

from ..decorators import admin_gestao_parque_informatico
from ..models import GuiaEntrega, GuiaEntregaItem  # ajusta se o nome do model for diferente


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url="/acesso_negado/")
@require_GET
def parque_informatico_guias_entrega_tabela(request):
    mostrar_todos = request.GET.get("mostrar_todos") in ("1", "true", "True", "yes", "sim")

    qs = (
        GuiaEntrega.objects
        .select_related("pessoa")  # ajusta se o campo tiver outro nome
        .order_by("-id")
    )

    if not mostrar_todos:
        qs = qs.filter(arquivado=False)

    guias = list(qs)
    guia_ids = [g.id for g in guias]

    itens = (
        GuiaEntregaItem.objects
        .select_related(
            "guia",
            "distribuicao__material",
            "distribuicao__local_atribuicao",
        )
        .filter(guia_id__in=guia_ids)
        .order_by("id")
    )

    itens_por_guia = {}
    for it in itens:
        itens_por_guia.setdefault(it.guia_id, []).append(it)

    html = render_to_string(
        "unidade/gestao_parque_informatico/partials/tabela_guias_entrega.html",
        {
            "guias": guias,
            "itens_por_guia": itens_por_guia,
            "mostrar_todos": mostrar_todos,
        },
        request=request
    )
    return JsonResponse({"html": html})


def _material_label(dist):
    m = dist.material
    marca_modelo = ""
    if m.marca and m.modelo:
        marca_modelo = f"{m.marca} / {m.modelo}"
    elif m.marca:
        marca_modelo = m.marca
    elif m.modelo:
        marca_modelo = m.modelo
    sn = m.sn or ""
    tipo = m.tipo or ""
    return f"{tipo} — {marca_modelo} — S/N: {sn}".strip(" —")


@require_GET
@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url="/acesso_negado/")
def parque_informatico_guia_editar_modal(request, guia_id):
    guia = get_object_or_404(
        GuiaEntrega.objects.select_related("pessoa"),
        pk=guia_id
    )

    form = GuiaEntregaForm(instance=guia)

    itens = (
        GuiaEntregaItem.objects
        .select_related("distribuicao__material", "distribuicao__local_atribuicao")
        .filter(guia=guia)
        .order_by("distribuicao__material__tipo", "distribuicao__material__marca", "distribuicao__material__modelo", "distribuicao__material__sn")
    )

    # elegíveis para adicionar: distribuições da pessoa, que ainda não estejam em guia
    elegiveis = (
        DistribuicaoMaterialInformatico.objects
        .select_related("material", "local_atribuicao", "guia_item__guia")
        .filter(pessoa_atribuicao=guia.pessoa)
        .exclude(guia_item__guia__arquivado=False)  # só exclui se houver guia ATIVA
        .order_by("material__tipo", "material__marca", "material__modelo", "material__sn")
    )

    html_form = render_to_string(
        "unidade/gestao_parque_informatico/modals/guia_editar_form.html",
        {
            "form": form,
            "guia": guia,
            "itens": itens,
            "elegiveis": elegiveis,
        },
        request=request
    )
    return JsonResponse({"html_form": html_form})


from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.template.loader import render_to_string
from django.utils import timezone
from django.views.decorators.http import require_POST

from ..decorators import admin_gestao_parque_informatico
from ..forms import GuiaEntregaForm
from ..models import (
    GuiaEntrega,
    GuiaEntregaItem,
    DistribuicaoMaterialInformatico,
    GuiaEntregaArquivo,
)

import re
from typing import Iterable, List

from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.http import JsonResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from ..decorators import admin_gestao_parque_informatico
from ..forms import GuiaEntregaForm
from ..models import (
    GuiaEntrega,
    GuiaEntregaItem,
    DistribuicaoMaterialInformatico,
    GuiaEntregaArquivo,
    GuiaEntregaArquivoItem,
)

_NUM_RE = re.compile(r"^\s*(\d{1,3})\s*/\s*(\d{4})\s*$")


# ---------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------
def _to_int_list(vals: Iterable[str]) -> List[int]:
    out: List[int] = []
    for v in vals:
        try:
            out.append(int(v))
        except Exception:
            pass
    return sorted(set(out))


def _snapshot_criar_arquivo_e_itens(*, guia: GuiaEntrega, pessoa_original, itens: List[GuiaEntregaItem], user):
    """
    Cria snapshot (GuiaEntregaArquivo) + linhas (GuiaEntregaArquivoItem),
    guardando tipo/marca/modelo/sn/observacoes por item.
    """
    pessoa_txt = str(pessoa_original)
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
        pessoa_texto=pessoa_txt,
        local_texto=local_txt or None,
        observacoes=(guia.observacoes or "")[:255] or None,
    )

    rows: List[GuiaEntregaArquivoItem] = []
    for it in itens:
        dist = it.distribuicao
        m = dist.material

        rows.append(
            GuiaEntregaArquivoItem(
                arquivo=arquivo,
                tipo=(m.tipo or "").strip(),
                marca=(m.marca or "").strip(),
                modelo=(m.modelo or "").strip(),
                sn=(m.sn or "").strip(),
                qtd=1,
                observacoes=(getattr(dist, "observacoes", "") or "")[:255] or None,
            )
        )

    if rows:
        GuiaEntregaArquivoItem.objects.bulk_create(rows)

    return arquivo


# ---------------------------------------------------------------------
# VIEW: EDITAR GUIA (POST) — cria snapshot ao arquivar e bloqueia depois
# ---------------------------------------------------------------------
@require_POST
@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url="/acesso_negado/")
def parque_informatico_guia_editar(request, guia_id):
    guia = get_object_or_404(GuiaEntrega, pk=guia_id)
    pessoa_original = guia.pessoa  # ✅ nunca muda

    form = GuiaEntregaForm(request.POST, instance=guia)

    remover_ids = request.POST.getlist("remover_ids[]") or request.POST.getlist("remover_ids")
    adicionar_ids = request.POST.getlist("adicionar_ids[]") or request.POST.getlist("adicionar_ids")

    remover_ids = _to_int_list(remover_ids)
    adicionar_ids = _to_int_list(adicionar_ids)

    eliminar_distribuicao = request.POST.get("eliminar_distribuicao") in ("1", "true", "True", "on", "yes", "sim")

    # -------------------------------------------------------------
    # Form inválido: devolve modal/HTML (se precisares)
    # -------------------------------------------------------------
    if not form.is_valid():
        # Mantém o teu comportamento atual (se estiveres a devolver html_form)
        # Aqui devolvemos só erro simples para não inventar templates.
        return JsonResponse({"ok": False, "erro": "Formulário inválido."}, status=200)

    # número/ano (o teu form já faz parse)
    # Se não tiveres parsed_numero(), adapta.
    try:
        numero_seq, ano = form.parsed_numero()
    except Exception:
        # fallback se o form não tiver parsed_numero()
        numero_str = (request.POST.get("numero_guia") or request.POST.get("numero") or guia.numero_formatado or "").strip()
        m = _NUM_RE.match(numero_str)
        if not m:
            return JsonResponse({"ok": False, "erro": "Número de guia inválido. Exemplo: 01/2026"}, status=200)
        numero_seq, ano = int(m.group(1)), int(m.group(2))

    with transaction.atomic():
        guia = GuiaEntrega.objects.select_for_update().get(pk=guia.pk)

        arquivo_existe = GuiaEntregaArquivo.objects.filter(guia=guia).exists()

        # ✅ Caso especial: guia marcada como arquivada, mas ainda sem snapshot
        if guia.arquivado and not arquivo_existe:
            itens = list(
                GuiaEntregaItem.objects.select_related(
                    "distribuicao__material",
                    "distribuicao__local_atribuicao",
                )
                .filter(guia=guia)
                .order_by("id")
            )

            _snapshot_criar_arquivo_e_itens(
                guia=guia,
                pessoa_original=pessoa_original,
                itens=itens,
                user=request.user,
            )

            # ✅ libertar distribuições para poderem entrar noutra guia
            GuiaEntregaItem.objects.filter(guia=guia).delete()

            # opcional: eliminar distribuições + itens
            if eliminar_distribuicao and itens:
                dist_ids = [it.distribuicao_id for it in itens]
                GuiaEntregaItem.objects.filter(guia=guia, distribuicao_id__in=dist_ids).delete()
                DistribuicaoMaterialInformatico.objects.filter(id__in=dist_ids).delete()

            return JsonResponse({"ok": True})

        # 🔒 Se já está arquivada e já existe snapshot -> bloqueia
        if guia.arquivado and arquivo_existe:
            return JsonResponse({"ok": False, "erro": "Esta guia já está arquivada e não pode ser alterada."}, status=200)

        # ✅ Unicidade do número no ano
        if GuiaEntrega.objects.filter(ano=ano, numero_seq=numero_seq).exclude(pk=guia.pk).exists():
            return JsonResponse({"ok": False, "erro": "Esse número de guia já existe nesse ano."}, status=200)

        # ✅ Guardar guia (pessoa fixa)
        guia_tmp = form.save(commit=False)
        guia_tmp.pessoa = pessoa_original
        guia_tmp.numero_seq = numero_seq
        guia_tmp.ano = ano
        guia_tmp.save()
        guia = guia_tmp

        # ✅ remover itens
        if remover_ids:
            GuiaEntregaItem.objects.filter(guia=guia, distribuicao_id__in=remover_ids).delete()

        # ✅ adicionar itens (evitar duplicados)
        if adicionar_ids:
            usados_ids = set(
                GuiaEntregaItem.objects.filter(distribuicao_id__in=adicionar_ids)
                .values_list("distribuicao_id", flat=True)
            )
            ids_para_add = [i for i in adicionar_ids if i not in usados_ids]

            if ids_para_add:
                dists = (
                    DistribuicaoMaterialInformatico.objects.filter(
                        id__in=ids_para_add,
                        pessoa_atribuicao=pessoa_original,
                    )
                    .select_for_update(of=("self",))
                )

                GuiaEntregaItem.objects.bulk_create(
                    [GuiaEntregaItem(guia=guia, distribuicao=d) for d in dists],
                    ignore_conflicts=True,
                )

        # ✅ Se o utilizador marcou "Arquivado": criar snapshot e bloquear a partir daí
        if guia.arquivado:
            itens = list(
                GuiaEntregaItem.objects.select_related(
                    "distribuicao__material",
                    "distribuicao__local_atribuicao",
                )
                .filter(guia=guia)
                .order_by("id")
            )

            _snapshot_criar_arquivo_e_itens(
                guia=guia,
                pessoa_original=pessoa_original,
                itens=itens,
                user=request.user,
            )

            if eliminar_distribuicao and itens:
                dist_ids = [it.distribuicao_id for it in itens]
                GuiaEntregaItem.objects.filter(guia=guia, distribuicao_id__in=dist_ids).delete()
                DistribuicaoMaterialInformatico.objects.filter(id__in=dist_ids).delete()

    return JsonResponse({"ok": True})


@require_GET
@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url="/acesso_negado/")
def parque_informatico_guia_apagar_modal(request, guia_id):
    guia = get_object_or_404(GuiaEntrega, pk=guia_id)
    html_form = render_to_string(
        "unidade/gestao_parque_informatico/modals/guia_apagar.html",
        {"guia": guia},
        request=request
    )
    return JsonResponse({"html_form": html_form})


@require_POST
@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url="/acesso_negado/")
def parque_informatico_guia_apagar(request, guia_id):
    guia = get_object_or_404(GuiaEntrega, pk=guia_id)

    with transaction.atomic():
        GuiaEntregaItem.objects.filter(guia=guia).delete()
        guia.delete()

    return JsonResponse({"ok": True})


from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.decorators.http import require_GET

from ..decorators import admin_gestao_parque_informatico
from ..models import GuiaEntrega, GuiaEntregaItem


@require_GET
@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url="/acesso_negado/")
def parque_informatico_guia_imprimir(request, guia_id):
    guia = get_object_or_404(
        GuiaEntrega.objects.select_related("pessoa"),
        pk=guia_id
    )

    itens = (
        GuiaEntregaItem.objects
        .select_related("distribuicao__material", "distribuicao__local_atribuicao")
        .filter(guia=guia)
        .order_by("id")
    )

    # a tua página de impressão espera "distribuicoes" — nós damos a lista de distribuicoes
    distribuicoes = [it.distribuicao for it in itens]

    # se a tua guia_entrega.html usa também "pessoa", damos
    pessoa = guia.pessoa

    return render(
        request,
        "unidade/gestao_parque_informatico/guia_entrega.html",  # <-- usa o teu template atual
        {
            "guia": guia,
            "pessoa": pessoa,
            "distribuicoes": distribuicoes,
        }
    )


from types import SimpleNamespace

from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404, render

from ..decorators import admin_gestao_parque_informatico
from ..models import GuiaEntrega, GuiaEntregaArquivo


@login_required(login_url="/login/")
@user_passes_test(admin_gestao_parque_informatico, login_url="/acesso_negado/")
def parque_informatico_guia_entrega_imprimir_arquivo(request, guia_id):
    guia = get_object_or_404(GuiaEntrega, pk=guia_id)
    arquivo = get_object_or_404(
        GuiaEntregaArquivo.objects.select_related("guia"),
        guia_id=guia.id
    )

    # construir "distribuicoes" fake compatível com o template
    distribuicoes = []
    for it in arquivo.itens.all().order_by("id"):
        material = SimpleNamespace(
            tipo=(it.tipo or ""),
            marca=(it.marca or ""),
            modelo=(it.modelo or ""),
            sn=(it.sn or ""),
            quantidade=(it.qtd or 1),
        )
        distribuicoes.append(
            SimpleNamespace(
                material=material,
                observacoes=(it.observacoes or ""),
            )
        )

    return render(
        request,
        "unidade/gestao_parque_informatico/guia_entrega_arquivo.html",
        {
            "guia": guia,
            "arquivo": arquivo,
            "data_guia": (arquivo.data_guia or ""),
            "pessoa": (arquivo.pessoa_texto or ""),
            "local": (arquivo.local_texto or ""),
            "distribuicoes": distribuicoes,  # ✅ o teu template usa isto
        },
    )
