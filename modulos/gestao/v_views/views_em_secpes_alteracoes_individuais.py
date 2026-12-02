# modulos/gestao/v_views/views_em_secpes_alteracoes_individuais.py
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse, HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.views.decorators.http import require_GET, require_POST
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from modulos.permissoes import admin_em_secpes_pessoal
from modulos.gestao.forms import (TiposAlteracaoIndividualForm, PessoaVinculadaAlteracoesIndividuaisForm)
from modulos.administracao.models import TiposAlteracaoIndividual, FormasPrestacaoServico
from modulos.pessoas.vinculadas.models import PessoaVinculada, PessoaVinculadaAlteracoesIndividuais
from django.urls import reverse
from django.utils import timezone


# ============================================================
# PÁGINAS
# ============================================================

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def views_em_secpes_pessoal_gestao_efetivos_alteracoes_individuais(request):
    tipos = TiposAlteracaoIndividual.objects.all().order_by("ordem")
    tipo_default_id = tipos.first().id if tipos.exists() else ""

    ano_atual = timezone.now().year
    anos = list(range(2025, ano_atual + 11))  # 2025..(ano_atual+10)

    return render(
        request,
        "gestao/comum/gestao_efetivos/alteracoes_individuais/index.html",
        {
            "tipos": tipos,
            "tipo_default_id": tipo_default_id,
            "ano_atual": ano_atual,
            "anos": anos,
        },
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def views_em_secpes_pessoal_gestao_efetivos_alteracoes_individuais_gestao_tipos(request):
    return render(
        request,
        "gestao/comum/gestao_efetivos/alteracoes_individuais/gestao_tipos/index.html",
    )


# ============================================================
# TABELAS (AJAX)
# ============================================================


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
@require_GET
def alteracoes_individuais_tabela(request):
    qs = PessoaVinculadaAlteracoesIndividuais.objects.all()

    # -------- ANO (default = ano atual)
    ano = request.GET.get("ano")
    if ano and str(ano).isdigit():
        ano = int(ano)
    else:
        ano = timezone.now().year

    qs = qs.filter(data__year=ano)

    # -------- TIPOS (como já tinhas)
    raw_items = request.GET.getlist("tipo_ids")
    tipo_ids = []
    for item in raw_items:
        for part in (item or "").split(","):
            part = part.strip()
            if part.isdigit():
                tipo_ids.append(int(part))

    if tipo_ids:
        qs = qs.filter(tipo_id__in=tipo_ids)

    qs = qs.select_related("tipo").order_by("-data", "tipo", "identificacao")

    html = render_to_string(
        "gestao/comum/gestao_efetivos/alteracoes_individuais/partials/tabela_alteracoes.html",
        {"alteracoes": qs},
        request=request,
    )
    return JsonResponse({"html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
@require_GET
def alteracoes_individuais_tipos_tabela(request):
    tipos = TiposAlteracaoIndividual.objects.all().order_by("ordem")
    html = render_to_string(
        "gestao/comum/gestao_efetivos/alteracoes_individuais/gestao_tipos/partials/tabela_tipos.html",
        {"tipos": tipos},
        request=request,
    )
    return JsonResponse({"html": html})


# ============================================================
# MODAIS - TIPOS (CRUD)
# ============================================================


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def alteracoes_individuais_tipo_criar_modal(request):
    action_url = reverse("alteracoes_individuais_tipo_criar_modal")

    if request.method == "POST":
        form = TiposAlteracaoIndividualForm(request.POST)
        if form.is_valid():
            form.save()
            return JsonResponse({"ok": True})
    else:
        form = TiposAlteracaoIndividualForm()

    html_form = render_to_string(
        "gestao/comum/gestao_efetivos/alteracoes_individuais/gestao_tipos/modals/tipo_form.html",
        {"form": form, "titulo": "Adicionar Tipo", "action_url": action_url},
        request=request,
    )
    return JsonResponse({"ok": False, "html_form": html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def alteracoes_individuais_tipo_editar_modal(request, pk):
    obj = get_object_or_404(TiposAlteracaoIndividual, pk=pk)
    action_url = reverse("alteracoes_individuais_tipo_editar_modal", args=[pk])

    if request.method == "POST":
        form = TiposAlteracaoIndividualForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            return JsonResponse({"ok": True})
    else:
        form = TiposAlteracaoIndividualForm(instance=obj)

    html_form = render_to_string(
        "gestao/comum/gestao_efetivos/alteracoes_individuais/gestao_tipos/modals/tipo_form.html",
        {"form": form, "titulo": "Editar Tipo", "action_url": action_url},
        request=request,
    )
    return JsonResponse({"ok": False, "html_form": html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def alteracoes_individuais_tipo_apagar_modal(request, pk):
    obj = get_object_or_404(TiposAlteracaoIndividual, pk=pk)
    action_url = reverse("alteracoes_individuais_tipo_apagar_modal", args=[pk])

    if request.method == "POST":
        obj.delete()
        return JsonResponse({"ok": True})

    html_form = render_to_string(
        "gestao/comum/gestao_efetivos/alteracoes_individuais/gestao_tipos/modals/tipo_apagar.html",
        {"obj": obj, "action_url": action_url},
        request=request,
    )
    return JsonResponse({"ok": False, "html_form": html_form})


# ============================================================
# MODAIS - ALTERAÇÕES INDIVIDUAIS (CRUD)
# ============================================================

def _pessoas_para_dropdown():
    """
    Todas as pessoas (exceto contas administrativas), independentemente da situação atual:
    uma alteração (ex.: promoção em 2025) continua a ser registável depois de a pessoa sair da unidade.
    Primeiro os ativos (por antiguidade), depois os restantes por nome.
    Valor = label porque 'identificacao' é TextField no model.
    """
    from django.db.models import Case, IntegerField, Value, When

    pessoas = (
        PessoaVinculada.objects
        .filter(conta_administrativa=False)
        .select_related(
            "user",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "user__pessoa_vinculada_identificacao__situacao_geral",
            "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
        )
        .annotate(_ativo=Case(
            When(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo", then=Value(0)),
            default=Value(1), output_field=IntegerField(),
        ))
        .order_by("_ativo", "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa", "nome")
    )

    return [
        (p.nim_posto_forma_arma_nome_completo, p.nim_posto_forma_arma_nome_completo)
        for p in pessoas
    ]


def _subunidades_para_dropdown():
    """Subunidades da unidade (abreviatura interna, ex.: CCS, CTm/BTm). Guardamos texto no model."""
    from modulos.pessoas.vinculadas.models import PessoaVinculadaColocacaoGeral
    Subunidades = PessoaVinculadaColocacaoGeral._meta.get_field("subunidade").related_model
    opcoes = []
    for s in Subunidades.objects.order_by("ordem", "abreviatura_interna"):
        abrev = (s.abreviatura_interna or s.abreviatura or "").strip()
        if abrev and (abrev, abrev) not in opcoes:
            opcoes.append((abrev, abrev))
    return opcoes


def _formas_para_dropdown():
    """
    Lista de abreviaturas de FormasPrestacaoServico para dropdown.
    Valor = label (guardamos texto no model).
    """
    qs = (
        FormasPrestacaoServico.objects
        .all()
        .order_by("ordem", "abreviatura")
    )

    opcoes = []
    for f in qs:
        abrev = (f.abreviatura or "").strip()
        if abrev:
            opcoes.append((abrev, abrev))
    return opcoes


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def alteracoes_individuais_criar_modal(request):
    tipo_id = request.GET.get("tipo_id") or None
    action_url = reverse("alteracoes_individuais_criar_modal")

    if request.method == "POST":
        form = PessoaVinculadaAlteracoesIndividuaisForm(request.POST)
        if form.is_valid():
            form.save()
            return JsonResponse({"ok": True})
    else:
        initial = {}
        if tipo_id:
            initial["tipo"] = tipo_id
        form = PessoaVinculadaAlteracoesIndividuaisForm(initial=initial)

    html_form = render_to_string(
        "gestao/comum/gestao_efetivos/alteracoes_individuais/modals/alteracao_form.html",
        {
            "form": form,
            "titulo": "Adicionar Alteração",
            "pessoas_opcoes": _pessoas_para_dropdown(),
            "formas_opcoes": _formas_para_dropdown(),
            "subunidades_opcoes": _subunidades_para_dropdown(),
            "action_url": action_url,
        },
        request=request,
    )
    return JsonResponse({"ok": False, "html_form": html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def alteracoes_individuais_editar_modal(request, pk):
    obj = get_object_or_404(PessoaVinculadaAlteracoesIndividuais, pk=pk)
    action_url = reverse("alteracoes_individuais_editar_modal", args=[pk])

    if request.method == "POST":
        form = PessoaVinculadaAlteracoesIndividuaisForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            return JsonResponse({"ok": True})
    else:
        form = PessoaVinculadaAlteracoesIndividuaisForm(instance=obj)

    html_form = render_to_string(
        "gestao/comum/gestao_efetivos/alteracoes_individuais/modals/alteracao_form.html",
        {
            "form": form,
            "titulo": "Editar Alteração",
            "pessoas_opcoes": _pessoas_para_dropdown(),
            "formas_opcoes": _formas_para_dropdown(),
            "subunidades_opcoes": _subunidades_para_dropdown(),
            "action_url": action_url,
            "obj": obj,
        },
        request=request,
    )
    return JsonResponse({"ok": False, "html_form": html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def alteracoes_individuais_apagar_modal(request, pk):
    obj = get_object_or_404(PessoaVinculadaAlteracoesIndividuais, pk=pk)
    action_url = reverse("alteracoes_individuais_apagar_modal", args=[pk])

    if request.method == "POST":
        obj.delete()
        return JsonResponse({"ok": True})

    html_form = render_to_string(
        "gestao/comum/gestao_efetivos/alteracoes_individuais/modals/alteracao_apagar.html",
        {"obj": obj, "action_url": action_url},
        request=request,
    )
    return JsonResponse({"ok": False, "html_form": html_form})
