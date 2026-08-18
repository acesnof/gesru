from django.http import HttpResponseRedirect
from modulos.gestao.forms import *
from modulos.unidade.models import *
from modulos.gestao.filters import *
from modulos.gestao.decorators import *
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from datetime import date
from modulos.gestao.forms import SOISRegistoCorrespondenciaForm
from modulos.gestao.models import SOISRegistoCorrespondencia
from modulos.gestao.forms import SOISCartoesMagneticosForm
from modulos.gestao.models import SOISCartoesMagneticos
import datetime
from urllib.parse import quote, urlencode
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import IntegerField, OuterRef, Q, Subquery, Sum
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404, redirect, render
from modulos.gestao.forms import (
    SOISEntregaMaterialForm,
    SOISMaterialForm,
    SOISRequisicaoMaterialForm,
)
from modulos.gestao.models import (
    SOISEntregaMaterial,
    SOISMaterial,
    SOISRequisicaoMaterial,
)
from modulos.gestao.decorators import admin_em_sois_sarg_ois
from modulos.gestao.forms import SOISPedidoParqueamentoForm
from modulos.gestao.models import SOISPedidoParqueamento
from modulos.pessoas.naovinculadas.models import PessoaNaoVinculada
from modulos.pessoas.vinculadas.models import FormandosPerfil, PessoaVinculada

from django.db.models import Prefetch
from django.http import JsonResponse
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone


# INÍCIO
@login_required(login_url="/login/")
@user_passes_test(admin_em_sois, login_url='/acesso_negado/')
def em_sois(request):
    return render(request, 'gestao/em/sois/index.html')


# ============================================================
# CREDENCIAÇÕES — NOVO BLOCO
# Substituir as views principais antigas de listagem/gestão.
# As views dos documentos de impressão podem permanecer.
# ============================================================

CREDENCIACOES_TEMPLATE = "gestao/em/sois/credenciacoes"


def _cred_vista(request):
    vista = request.GET.get("vista", "validas")
    permitidas = {"validas", "processo", "global", "efetivo", "funcoes"}
    return vista if vista in permitidas else "validas"


def _cred_pesquisa(request):
    return (request.GET.get("q") or "").strip()


def _cred_base_pessoas(ativas=True):
    qs = PessoaVinculada.objects.filter(
        conta_administrativa=False,
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso=(
            "Regimento de Transmissões"
        ),
    )

    if ativas:
        qs = qs.filter(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=[
                "Ativo",
                "Adido",
                "Adido Permanente",
                "Soldado Recruta",
            ]
        )

    return qs.select_related(
        "user",
        "user__pessoa_vinculada_identificacao",
        "user__pessoa_vinculada_identificacao__posto_categoria_civil",
        "user__pessoa_vinculada_colocacao",
        "user__pessoa_vinculada_colocacao__subunidade",
        "user__pessoa_vinculada_funcao",
        "user__pessoa_vinculada_foto",
    ).distinct()


def _cred_aplicar_pesquisa(qs, pesquisa):
    if not pesquisa:
        return qs

    return qs.filter(
        Q(user__username__icontains=pesquisa)
        | Q(nome__icontains=pesquisa)
        | Q(apelido_em_uso__icontains=pesquisa)
        | Q(user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura__icontains=pesquisa)
        | Q(user__pessoa_vinculada_funcao__funcao__icontains=pesquisa)
        | Q(user__pessoa_vinculada_funcao__funcao_extenso__icontains=pesquisa)
        | Q(user__pessoa_vinculada_credenciacoes__grau__grau__icontains=pesquisa)
        | Q(user__pessoa_vinculada_credenciacoes__nr_certificado__icontains=pesquisa)
        | Q(user__pessoa_vinculada_credenciacoes__despacho__icontains=pesquisa)
    ).distinct()


def _cred_pessoas(request):
    hoje = timezone.localdate()
    vista = _cred_vista(request)
    pesquisa = _cred_pesquisa(request)
    pessoas = _cred_base_pessoas(ativas=(vista != "global"))

    credenciais = PessoaVinculadaCredenciacoes.objects.select_related(
        "grau"
    ).order_by("-data_fim", "-data_inicio", "-id")

    if vista == "validas":
        credenciais = credenciais.filter(
            Q(data_fim__gte=hoje) | Q(data_fim__isnull=True),
            aguardar_despacho=False,
        )
        pessoas = pessoas.filter(
            user__pessoa_vinculada_credenciacoes__in=credenciais
        )
    elif vista == "processo":
        credenciais = credenciais.filter(aguardar_despacho=True)
        pessoas = pessoas.filter(
            user__pessoa_vinculada_credenciacoes__in=credenciais
        )
    elif vista == "global":
        pessoas = _cred_base_pessoas(ativas=False).filter(
            user__pessoa_vinculada_credenciacoes__isnull=False
        )
    elif vista in {"efetivo", "funcoes"}:
        pass

    pessoas = _cred_aplicar_pesquisa(pessoas, pesquisa)
    pessoas = pessoas.prefetch_related(
        Prefetch(
            "user__pessoa_vinculada_credenciacoes",
            queryset=credenciais,
            to_attr="credenciais_filtradas",
        )
    ).order_by(
        "user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem",
        "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa",
        "nome",
    )

    resultado = []

    for pessoa in pessoas:
        credenciais_exibidas = list(
            getattr(
                pessoa.user,
                "credenciais_filtradas",
                [],
            )
        )

        # A tabela principal apresenta todas as credenciações
        # correspondentes à vista selecionada.
        pessoa.credenciais_exibidas = credenciais_exibidas

        # Mantido apenas para compatibilidade com templates antigos.
        pessoa.credencial_atual = (
            credenciais_exibidas[0]
            if credenciais_exibidas
            else None
        )

        resultado.append(pessoa)

    return resultado


def _cred_stats():
    hoje = timezone.localdate()
    return {
        "validas": PessoaVinculadaCredenciacoes.objects.filter(
            Q(data_fim__gte=hoje) | Q(data_fim__isnull=True),
            aguardar_despacho=False,
        ).count(),
        "processo": PessoaVinculadaCredenciacoes.objects.filter(
            aguardar_despacho=True
        ).count(),
        "expiradas": PessoaVinculadaCredenciacoes.objects.filter(
            data_fim__lt=hoje,
            aguardar_despacho=False,
        ).count(),
        "efetivo": _cred_base_pessoas(ativas=True).count(),
    }


def _cred_contexto(request):
    stats = _cred_stats()
    return {
        "vista": _cred_vista(request),
        "pesquisa": _cred_pesquisa(request),
        "pessoas": _cred_pessoas(request),
        "hoje": timezone.localdate(),
        "total_validas": stats["validas"],
        "total_processo": stats["processo"],
        "total_expiradas": stats["expiradas"],
        "total_efetivo": stats["efetivo"],
    }


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_credenciacoes_credenciados(request):
    return render(
        request,
        f"{CREDENCIACOES_TEMPLATE}/index.html",
        _cred_contexto(request),
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_credenciacoes_tabela(request):
    contexto = _cred_contexto(request)
    html = render_to_string(
        f"{CREDENCIACOES_TEMPLATE}/partials/_tabela.html",
        contexto,
        request=request,
    )
    stats = _cred_stats()
    return JsonResponse({
        "success": True,
        "html": html,
        "stats": stats,
    })


def _cred_preparar_form(form):
    campos_data = {
        "data_inicio_processo",
        "data_inicio_funcao",
        "data_inicio",
        "data_fim",
        "data_despacho",
    }
    for nome, campo in form.fields.items():
        classes = campo.widget.attrs.get("class", "").split()
        if getattr(campo.widget, "input_type", "") != "checkbox":
            if "form-control" not in classes:
                classes.append("form-control")
        if nome in campos_data:
            classes.append("js-cred-date")
            campo.widget.attrs["autocomplete"] = "off"
        campo.widget.attrs["class"] = " ".join(dict.fromkeys(classes))
    return form


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_credenciacoes_modal_gerir(request, pk):
    pessoa = get_object_or_404(PessoaVinculada, pk=pk)
    cred_id = request.GET.get("credenciacao")
    credenciacao = None

    if cred_id:
        credenciacao = get_object_or_404(
            PessoaVinculadaCredenciacoes,
            pk=cred_id,
            user=pessoa.user,
        )

    form = _cred_preparar_form(
        PessoaVinculadaCredenciacoesForm(
            request.POST or None,
            instance=credenciacao,
            initial={"user": pessoa.user.pk},
        )
    )

    if request.method == "POST" and form.is_valid():
        objeto = form.save(commit=False)
        objeto.user = pessoa.user
        objeto.save()
        return JsonResponse({
            "success": True,
            "message": (
                "Credenciação atualizada com sucesso."
                if credenciacao
                else "Credenciação adicionada com sucesso."
            ),
        })

    html = render_to_string(
        f"{CREDENCIACOES_TEMPLATE}/modals/_form_credenciacao.html",
        {
            "form": form,
            "pessoa": pessoa,
            "credenciacao": credenciacao,
        },
        request=request,
    )
    return JsonResponse({"success": False, "html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_credenciacoes_modal_funcao(request, pk):
    pessoa = get_object_or_404(PessoaVinculada, pk=pk)
    funcao = PessoaVinculadaFuncoes.objects.filter(
        user=pessoa.user
    ).first()

    form = _cred_preparar_form(
        PessoaVinculadaFuncoesForm(
            request.POST or None,
            instance=funcao,
            initial={"user": pessoa.user.pk},
        )
    )

    if request.method == "POST" and form.is_valid():
        objeto = form.save(commit=False)
        objeto.user = pessoa.user
        objeto.save()
        return JsonResponse({
            "success": True,
            "message": "Função atualizada com sucesso.",
        })

    html = render_to_string(
        f"{CREDENCIACOES_TEMPLATE}/modals/_form_funcao.html",
        {"form": form, "pessoa": pessoa},
        request=request,
    )
    return JsonResponse({"success": False, "html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_credenciacoes_modal_documentos(request, pk, pkk):
    pessoa = get_object_or_404(PessoaVinculada, pk=pk)
    credenciacao = get_object_or_404(
        PessoaVinculadaCredenciacoes,
        pk=pkk,
        user=pessoa.user,
    )
    html = render_to_string(
        f"{CREDENCIACOES_TEMPLATE}/modals/_documentos.html",
        {"pessoa": pessoa, "credenciacao": credenciacao},
        request=request,
    )
    return JsonResponse({"success": True, "html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_credenciacoes_modal_apagar(request, pk, pkk):
    pessoa = get_object_or_404(PessoaVinculada, pk=pk)
    credenciacao = get_object_or_404(
        PessoaVinculadaCredenciacoes,
        pk=pkk,
        user=pessoa.user,
    )

    if request.method == "POST":
        credenciacao.delete()
        return JsonResponse({
            "success": True,
            "message": "Credenciação apagada com sucesso.",
        })

    html = render_to_string(
        f"{CREDENCIACOES_TEMPLATE}/modals/_apagar.html",
        {"pessoa": pessoa, "credenciacao": credenciacao},
        request=request,
    )
    return JsonResponse({"success": True, "html": html})


# Compatibilidade com os URLs antigos:
def em_sois_credenciacoes_em_processo(request):
    query = urlencode({"vista": "processo"})
    return redirect(
        f"{reverse('em_sois_credenciacoes_credenciados')}?{query}"
    )


def em_sois_credenciacoes_credenciados_global(request):
    query = urlencode({"vista": "global"})
    return redirect(
        f"{reverse('em_sois_credenciacoes_credenciados')}?{query}"
    )


def em_sois_credenciacoes_efetivo_atual(request):
    query = urlencode({"vista": "efetivo"})
    return redirect(
        f"{reverse('em_sois_credenciacoes_credenciados')}?{query}"
    )


def em_sois_credenciacoes_funcoes(request):
    query = urlencode({"vista": "funcoes"})
    return redirect(
        f"{reverse('em_sois_credenciacoes_credenciados')}?{query}"
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_credenciacoes_funcoes_global(request):
    query = urlencode({"vista": "funcoes"})
    return redirect(
        f"{reverse('em_sois_credenciacoes_credenciados')}?{query}"
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_credenciacoes_efetivo_global(request):
    query = urlencode({"vista": "global"})
    return redirect(
        f"{reverse('em_sois_credenciacoes_credenciados')}?{query}"
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_credenciacoes_credenciados_funcoes_editar(request, pk=None):
    return redirect(
        reverse("em_sois_credenciacoes_credenciados")
        + "?vista=funcoes"
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_credenciacoes_gerir(request, pk=None):
    return redirect(
        reverse("em_sois_credenciacoes_credenciados")
        + "?vista=efetivo"
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_credenciacoes_editar(request, pk=None, pkk=None):
    return redirect(
        reverse("em_sois_credenciacoes_credenciados")
        + "?vista=global"
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_credenciacoes_apagar(request, pk=None, pkk=None):
    credenciacao = get_object_or_404(
        PessoaVinculadaCredenciacoes,
        pk=pkk,
        user_id=pk,
    )
    credenciacao.delete()
    return redirect("em_sois_credenciacoes_credenciados")


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_credenciacoes_apagar2(request, pk=None, pkk=None):
    credenciacao = get_object_or_404(
        PessoaVinculadaCredenciacoes,
        pk=pkk,
        user_id=pk,
    )
    credenciacao.delete()
    return redirect(
        reverse("em_sois_credenciacoes_credenciados")
        + "?vista=global"
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_credenciacoes_credenciados_imprimir(request):
    credenciados = 1
    hoje = timezone.now().date()
    pessoas_vinculadas_credenciacoes = PessoaVinculadaCredenciacoes.objects.filter(Q(data_fim__gte=hoje)).values_list(
        'user_id')
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    context = {
        "credenciados": credenciados,
        "hoje": hoje,
        "pessoas_vinculadas": pessoas_vinculadas,
    }

    return render(request, 'gestao/em/sois/credenciacoes/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_credenciacoes_em_processo_imprimir(request):
    em_processo = 1
    hoje = timezone.now().date()
    pessoas_vinculadas_credenciacoes = PessoaVinculadaCredenciacoes.objects.filter(
        Q(aguardar_despacho=True)).values_list('user_id')
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    context = {
        "em_processo": em_processo,
        "hoje": hoje,
        "pessoas_vinculadas": pessoas_vinculadas,
    }

    return render(request, 'gestao/em/sois/credenciacoes/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_credenciacoes_drc(request, pk=None, pkk=None):
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_credenciacao = get_object_or_404(
        PessoaVinculadaCredenciacoes,
        id=pkk,
        user=pessoa_vinculada.user,
    )
    dados = SOISDadosCredenciacao.objects.get(id=1)
    form = SOISDadosCredenciacaoForm(request.POST or None, request.FILES or None, instance=dados)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dados atualizados com sucesso!')
        return HttpResponseRedirect(
            reverse(
                "em_sois_credenciacoes_drc",
                kwargs={"pk": pk, "pkk": pkk},
            )
        )

    context = {
        "pessoa_vinculada": pessoa_vinculada,
        "pessoa_vinculada_credenciacao": pessoa_vinculada_credenciacao,
        "dados": dados,
        "form": form,
    }

    return render(request, 'gestao/em/sois/credenciacoes/drc.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_credenciacoes_dch(request, pk=None, pkk=None):
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_credenciacao = get_object_or_404(
        PessoaVinculadaCredenciacoes,
        id=pkk,
        user=pessoa_vinculada.user,
    )
    dados = SOISDadosCredenciacao.objects.get(id=1)
    form = SOISDadosCredenciacaoForm(request.POST or None, request.FILES or None, instance=dados)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dados atualizados com sucesso!')
        return HttpResponseRedirect(
            reverse(
                request.resolver_match.url_name,
                kwargs={"pk": pk, "pkk": pkk},
            )
        )

    context = {
        "pessoa_vinculada": pessoa_vinculada,
        "pessoa_vinculada_credenciacao": pessoa_vinculada_credenciacao,
        "dados": dados,
        "form": form,
    }

    return render(request, 'gestao/em/sois/credenciacoes/dch.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_credenciacoes_ddc(request, pk=None, pkk=None):
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_credenciacao = get_object_or_404(
        PessoaVinculadaCredenciacoes,
        id=pkk,
        user=pessoa_vinculada.user,
    )
    dados = SOISDadosCredenciacao.objects.get(id=1)
    form = SOISDadosCredenciacaoForm(request.POST or None, request.FILES or None, instance=dados)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dados atualizados com sucesso!')
        return HttpResponseRedirect(
            reverse(
                request.resolver_match.url_name,
                kwargs={"pk": pk, "pkk": pkk},
            )
        )

    context = {
        "pessoa_vinculada": pessoa_vinculada,
        "pessoa_vinculada_credenciacao": pessoa_vinculada_credenciacao,
        "dados": dados,
        "form": form,
    }

    return render(request, 'gestao/em/sois/credenciacoes/ddc.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_credenciacoes_decl_conhecimento_cp_cjm(request, pk=None, pkk=None):
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_credenciacao = get_object_or_404(
        PessoaVinculadaCredenciacoes,
        id=pkk,
        user=pessoa_vinculada.user,
    )
    dados = SOISDadosCredenciacao.objects.get(id=1)
    form = SOISDadosCredenciacaoForm(request.POST or None, request.FILES or None, instance=dados)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dados atualizados com sucesso!')
        return HttpResponseRedirect(
            reverse(
                request.resolver_match.url_name,
                kwargs={"pk": pk, "pkk": pkk},
            )
        )

    context = {
        "pessoa_vinculada": pessoa_vinculada,
        "pessoa_vinculada_credenciacao": pessoa_vinculada_credenciacao,
        "dados": dados,
        "form": form,
    }

    return render(request, 'gestao/em/sois/credenciacoes/decl_conhecimento_cp_cjm.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_credenciacoes_decl_responsabilidade(request, pk=None, pkk=None):
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_credenciacao = get_object_or_404(
        PessoaVinculadaCredenciacoes,
        id=pkk,
        user=pessoa_vinculada.user,
    )
    dados = SOISDadosCredenciacao.objects.get(id=1)
    form = SOISDadosCredenciacaoForm(request.POST or None, request.FILES or None, instance=dados)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dados atualizados com sucesso!')
        return HttpResponseRedirect(
            reverse(
                request.resolver_match.url_name,
                kwargs={"pk": pk, "pkk": pkk},
            )
        )

    context = {
        "pessoa_vinculada": pessoa_vinculada,
        "pessoa_vinculada_credenciacao": pessoa_vinculada_credenciacao,
        "dados": dados,
        "form": form,
    }

    return render(request, 'gestao/em/sois/credenciacoes/decl_responsabilidade.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_credenciacoes_info_rgpd(request, pk=None, pkk=None):
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_credenciacao = get_object_or_404(
        PessoaVinculadaCredenciacoes,
        id=pkk,
        user=pessoa_vinculada.user,
    )
    dados = SOISDadosCredenciacao.objects.get(id=1)
    form = SOISDadosCredenciacaoForm(request.POST or None, request.FILES or None, instance=dados)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dados atualizados com sucesso!')
        return HttpResponseRedirect(
            reverse(
                request.resolver_match.url_name,
                kwargs={"pk": pk, "pkk": pkk},
            )
        )

    context = {
        "pessoa_vinculada": pessoa_vinculada,
        "pessoa_vinculada_credenciacao": pessoa_vinculada_credenciacao,
        "dados": dados,
        "form": form,
    }

    return render(request, 'gestao/em/sois/credenciacoes/info_rgpd.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_credenciacoes_pesquisas_relacao(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    hoje = timezone.now().date()

    data = request.GET.get('data')
    get_nac = request.GET.get('get_nac')
    get_nato = request.GET.get('get_nato')
    get_ue = request.GET.get('get_ue')

    nenhuma_marca_enviada = not any([get_nac, get_nato, get_ue])
    if nenhuma_marca_enviada:
        get_nac = '1'

    if data != '' and data is not None:
        data_x = datetime.datetime.strptime(data, "%d/%m/%Y")
        data_c = data_x.date()
    else:
        data_c = timezone.now().date()

    if get_nac != '' and get_nac is not None:
        Nac = 1
        NN = "N"
    else:
        Nac = 0
        NN = "NN"

    if get_nato != '' and get_nato is not None:
        Nato = 1
        OO = "O"
    else:
        Nato = 0
        OO = "OO"

    if get_ue != '' and get_ue is not None:
        Ue = 1
        EE = "E"
    else:
        Ue = 0
        EE = "EE"

    pessoas_vinculadas_1 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[:20]

    pessoas_vinculadas_2 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[20:40]

    pessoas_vinculadas_3 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[40:60]

    pessoas_vinculadas_4 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[60:80]

    pessoas_vinculadas_5 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[80:100]

    pessoas_vinculadas_6 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[100:120]

    pessoas_vinculadas_7 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[120:140]

    pessoas_vinculadas_8 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[140:160]

    pessoas_vinculadas_9 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[160:180]

    pessoas_vinculadas_10 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[180:200]

    pessoas_vinculadas_11 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[200:220]

    pessoas_vinculadas_12 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[220:240]

    pessoas_vinculadas_13 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[240:260]

    pessoas_vinculadas_14 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[260:280]

    pessoas_vinculadas_15 = PessoaVinculadaCredenciacoes.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(data_fim__gte=data_c) &
        (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'grau__ordem')[280:300]

    nr_pessoas_vinculadas_1 = pessoas_vinculadas_1.count()
    nr_pessoas_vinculadas_2 = pessoas_vinculadas_2.count()
    nr_pessoas_vinculadas_3 = pessoas_vinculadas_3.count()
    nr_pessoas_vinculadas_4 = pessoas_vinculadas_4.count()
    nr_pessoas_vinculadas_5 = pessoas_vinculadas_5.count()
    nr_pessoas_vinculadas_6 = pessoas_vinculadas_6.count()
    nr_pessoas_vinculadas_7 = pessoas_vinculadas_7.count()
    nr_pessoas_vinculadas_8 = pessoas_vinculadas_8.count()
    nr_pessoas_vinculadas_9 = pessoas_vinculadas_9.count()
    nr_pessoas_vinculadas_10 = pessoas_vinculadas_10.count()
    nr_pessoas_vinculadas_11 = pessoas_vinculadas_11.count()
    nr_pessoas_vinculadas_12 = pessoas_vinculadas_12.count()
    nr_pessoas_vinculadas_13 = pessoas_vinculadas_13.count()
    nr_pessoas_vinculadas_14 = pessoas_vinculadas_14.count()
    nr_pessoas_vinculadas_15 = pessoas_vinculadas_15.count()
    nr_pessoas_vinculadas = nr_pessoas_vinculadas_1 + nr_pessoas_vinculadas_2 + nr_pessoas_vinculadas_3 + nr_pessoas_vinculadas_4 + nr_pessoas_vinculadas_5 + nr_pessoas_vinculadas_6 + nr_pessoas_vinculadas_7 + nr_pessoas_vinculadas_8 + nr_pessoas_vinculadas_9 + nr_pessoas_vinculadas_10 + nr_pessoas_vinculadas_11 + nr_pessoas_vinculadas_12 + nr_pessoas_vinculadas_13 + nr_pessoas_vinculadas_14 + nr_pessoas_vinculadas_15

    linhas_extra_pag_1 = 20 - nr_pessoas_vinculadas_1
    loop_linhas_extra_pag_1 = range(1, linhas_extra_pag_1)
    linhas_extra_pag_2 = 20 - nr_pessoas_vinculadas_2
    loop_linhas_extra_pag_2 = range(1, linhas_extra_pag_2)
    linhas_extra_pag_3 = 20 - nr_pessoas_vinculadas_3
    loop_linhas_extra_pag_3 = range(1, linhas_extra_pag_3)
    linhas_extra_pag_4 = 20 - nr_pessoas_vinculadas_4
    loop_linhas_extra_pag_4 = range(1, linhas_extra_pag_4)
    linhas_extra_pag_5 = 20 - nr_pessoas_vinculadas_5
    loop_linhas_extra_pag_5 = range(1, linhas_extra_pag_5)
    linhas_extra_pag_6 = 20 - nr_pessoas_vinculadas_6
    loop_linhas_extra_pag_6 = range(1, linhas_extra_pag_6)
    linhas_extra_pag_7 = 20 - nr_pessoas_vinculadas_7
    loop_linhas_extra_pag_7 = range(1, linhas_extra_pag_7)
    linhas_extra_pag_8 = 20 - nr_pessoas_vinculadas_8
    loop_linhas_extra_pag_8 = range(1, linhas_extra_pag_8)
    linhas_extra_pag_9 = 20 - nr_pessoas_vinculadas_9
    loop_linhas_extra_pag_9 = range(1, linhas_extra_pag_9)
    linhas_extra_pag_10 = 20 - nr_pessoas_vinculadas_10
    loop_linhas_extra_pag_10 = range(1, linhas_extra_pag_10)
    linhas_extra_pag_11 = 20 - nr_pessoas_vinculadas_11
    loop_linhas_extra_pag_11 = range(1, linhas_extra_pag_11)
    linhas_extra_pag_12 = 20 - nr_pessoas_vinculadas_12
    loop_linhas_extra_pag_12 = range(1, linhas_extra_pag_12)
    linhas_extra_pag_13 = 20 - nr_pessoas_vinculadas_13
    loop_linhas_extra_pag_13 = range(1, linhas_extra_pag_13)
    linhas_extra_pag_14 = 20 - nr_pessoas_vinculadas_14
    loop_linhas_extra_pag_14 = range(1, linhas_extra_pag_14)
    linhas_extra_pag_15 = 20 - nr_pessoas_vinculadas_15
    loop_linhas_extra_pag_15 = range(1, linhas_extra_pag_15)

    if nr_pessoas_vinculadas <= 20:
        F1 = 1
        F2 = 0
        F3 = 0
        F4 = 0
        F5 = 0
        F6 = 0
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 1
    elif nr_pessoas_vinculadas > 20 and nr_pessoas_vinculadas <= 40:
        F1 = 1
        F2 = 1
        F3 = 0
        F4 = 0
        F5 = 0
        F6 = 0
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 2
    elif nr_pessoas_vinculadas > 40 and nr_pessoas_vinculadas <= 60:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 0
        F5 = 0
        F6 = 0
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 3
    elif nr_pessoas_vinculadas > 60 and nr_pessoas_vinculadas <= 80:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 0
        F6 = 0
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 4
    elif nr_pessoas_vinculadas > 80 and nr_pessoas_vinculadas <= 100:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 0
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 5
    elif nr_pessoas_vinculadas > 100 and nr_pessoas_vinculadas <= 120:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 6
    elif nr_pessoas_vinculadas > 120 and nr_pessoas_vinculadas <= 140:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 7
    elif nr_pessoas_vinculadas > 140 and nr_pessoas_vinculadas <= 160:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 8
    elif nr_pessoas_vinculadas > 160 and nr_pessoas_vinculadas <= 180:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 9
    elif nr_pessoas_vinculadas > 180 and nr_pessoas_vinculadas <= 200:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 1
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 10
    elif nr_pessoas_vinculadas > 200 and nr_pessoas_vinculadas <= 220:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 1
        F11 = 1
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 11
    elif nr_pessoas_vinculadas > 220 and nr_pessoas_vinculadas <= 240:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 1
        F11 = 1
        F12 = 1
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 12
    elif nr_pessoas_vinculadas > 240 and nr_pessoas_vinculadas <= 260:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 1
        F11 = 1
        F12 = 1
        F13 = 1
        F14 = 0
        F15 = 0
        total_pag = 13
    elif nr_pessoas_vinculadas > 260 and nr_pessoas_vinculadas <= 280:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 1
        F11 = 1
        F12 = 1
        F13 = 1
        F14 = 1
        F15 = 0
        total_pag = 14
    elif nr_pessoas_vinculadas > 280 and nr_pessoas_vinculadas <= 300:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 1
        F11 = 1
        F12 = 1
        F13 = 1
        F14 = 1
        F15 = 1
        total_pag = 15
    else:
        F1 = 0
        F2 = 0
        F3 = 0
        F4 = 0
        F5 = 0
        F6 = 0
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 0

    graus = GrausCredenciacoes.objects.all()

    dados = SOISDadosCredenciacao.objects.get(id=1)

    form = SOISDadosCredenciacaoForm(
        request.POST or None,
        request.FILES or None,
        instance=dados,
    )

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(
            request,
            "Dados de assinatura atualizados com sucesso!",
        )

        parametros = request.GET.urlencode()
        url_retorno = reverse(request.resolver_match.url_name)

        if parametros:
            url_retorno = f"{url_retorno}?{parametros}"

        return HttpResponseRedirect(url_retorno)

    context = {
        "graus": graus,
        "Nac": Nac,
        "Nato": Nato,
        "Ue": Ue,
        "form": form,
        "dados": dados,
        "feriados_anuais": feriados_anuais,
        "hoje": hoje,
        "data_c": data_c,
        "NN": NN,
        "OO": OO,
        "EE": EE,
        "pessoas_vinculadas_1": pessoas_vinculadas_1,
        "pessoas_vinculadas_2": pessoas_vinculadas_2,
        "pessoas_vinculadas_3": pessoas_vinculadas_3,
        "pessoas_vinculadas_4": pessoas_vinculadas_4,
        "pessoas_vinculadas_5": pessoas_vinculadas_5,
        "pessoas_vinculadas_6": pessoas_vinculadas_6,
        "pessoas_vinculadas_7": pessoas_vinculadas_7,
        "pessoas_vinculadas_8": pessoas_vinculadas_8,
        "pessoas_vinculadas_9": pessoas_vinculadas_9,
        "pessoas_vinculadas_10": pessoas_vinculadas_10,
        "pessoas_vinculadas_11": pessoas_vinculadas_11,
        "pessoas_vinculadas_12": pessoas_vinculadas_12,
        "pessoas_vinculadas_13": pessoas_vinculadas_13,
        "pessoas_vinculadas_14": pessoas_vinculadas_14,
        "pessoas_vinculadas_15": pessoas_vinculadas_15,
        "nr_pessoas_vinculadas": nr_pessoas_vinculadas,
        "F1": F1,
        "F2": F2,
        "F3": F3,
        "F4": F4,
        "F5": F5,
        "F6": F6,
        "F7": F7,
        "F8": F8,
        "F9": F9,
        "F10": F10,
        "F11": F11,
        "F12": F12,
        "F13": F13,
        "F14": F14,
        "F15": F15,
        "total_pag": total_pag,
        "loop_linhas_extra_pag_1": loop_linhas_extra_pag_1,
        "loop_linhas_extra_pag_2": loop_linhas_extra_pag_2,
        "loop_linhas_extra_pag_3": loop_linhas_extra_pag_3,
        "loop_linhas_extra_pag_4": loop_linhas_extra_pag_4,
        "loop_linhas_extra_pag_5": loop_linhas_extra_pag_5,
        "loop_linhas_extra_pag_6": loop_linhas_extra_pag_6,
        "loop_linhas_extra_pag_7": loop_linhas_extra_pag_7,
        "loop_linhas_extra_pag_8": loop_linhas_extra_pag_8,
        "loop_linhas_extra_pag_9": loop_linhas_extra_pag_9,
        "loop_linhas_extra_pag_10": loop_linhas_extra_pag_10,
        "loop_linhas_extra_pag_11": loop_linhas_extra_pag_11,
        "loop_linhas_extra_pag_12": loop_linhas_extra_pag_12,
        "loop_linhas_extra_pag_13": loop_linhas_extra_pag_13,
        "loop_linhas_extra_pag_14": loop_linhas_extra_pag_14,
        "loop_linhas_extra_pag_15": loop_linhas_extra_pag_15,
    }

    return render(request, 'gestao/em/sois/credenciacoes/relacao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_credenciacoes_pesquisas_lista(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    hoje = timezone.now().date()

    data = request.GET.get('data')
    get_nac = request.GET.get('get_nac')
    get_nato = request.GET.get('get_nato')
    get_ue = request.GET.get('get_ue')

    nenhuma_marca_enviada = not any([get_nac, get_nato, get_ue])
    if nenhuma_marca_enviada:
        get_nac = '1'

    if data != '' and data is not None:
        data_x = datetime.datetime.strptime(data, "%d/%m/%Y")
        data_c = data_x.date()
    else:
        data_c = timezone.now().date()

    if get_nac != '' and get_nac is not None:
        Nac = 1
        NN = "N"
        Nato = 0
        OO = "X"
        Ue = 0
        EE = "X"
        pessoas_vinculadas_credenciacoes = PessoaVinculadaCredenciacoes.objects.filter(
            Q(data_fim__gte=data_c) &
            (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
        ).values_list('user_id')

    elif get_nato != '' and get_nato is not None:
        Nac = 0
        NN = "X"
        Nato = 1
        OO = "O"
        Ue = 0
        EE = "X"
        pessoas_vinculadas_credenciacoes = PessoaVinculadaCredenciacoes.objects.filter(
            Q(data_fim__gte=data_c) &
            (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
        ).values_list('user_id')

    elif get_ue != '' and get_ue is not None:
        Nac = 0
        NN = "X"
        Nato = 0
        OO = "X"
        Ue = 1
        EE = "E"
        pessoas_vinculadas_credenciacoes = PessoaVinculadaCredenciacoes.objects.filter(
            Q(data_fim__gte=data_c) &
            (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
        ).values_list('user_id')
    else:
        Nac = 0
        NN = "X"
        Nato = 0
        OO = "X"
        Ue = 0
        EE = "X"
        pessoas_vinculadas_credenciacoes = PessoaVinculadaCredenciacoes.objects.filter(
            Q(data_fim__gte=data_c) &
            (Q(grau__tipo_abreviatura=NN) | Q(grau__tipo_abreviatura=OO) | Q(grau__tipo_abreviatura=EE))
        ).values_list('user_id')

    pessoas_vinculadas_1 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[:20]

    pessoas_vinculadas_2 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[20:40]

    pessoas_vinculadas_3 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[40:60]

    pessoas_vinculadas_4 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[60:80]

    pessoas_vinculadas_5 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[80:100]

    pessoas_vinculadas_6 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[100:120]

    pessoas_vinculadas_7 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[120:140]

    pessoas_vinculadas_8 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[140:160]

    pessoas_vinculadas_9 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[160:180]

    pessoas_vinculadas_10 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[180:200]

    pessoas_vinculadas_11 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[200:220]

    pessoas_vinculadas_12 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[220:240]

    pessoas_vinculadas_13 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[240:260]

    pessoas_vinculadas_14 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[260:280]

    pessoas_vinculadas_15 = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_funcao__data_inicio__isnull=False) &
        Q(id__in=pessoas_vinculadas_credenciacoes)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')[280:300]

    nr_pessoas_vinculadas_1 = pessoas_vinculadas_1.count()
    nr_pessoas_vinculadas_2 = pessoas_vinculadas_2.count()
    nr_pessoas_vinculadas_3 = pessoas_vinculadas_3.count()
    nr_pessoas_vinculadas_4 = pessoas_vinculadas_4.count()
    nr_pessoas_vinculadas_5 = pessoas_vinculadas_5.count()
    nr_pessoas_vinculadas_6 = pessoas_vinculadas_6.count()
    nr_pessoas_vinculadas_7 = pessoas_vinculadas_7.count()
    nr_pessoas_vinculadas_8 = pessoas_vinculadas_8.count()
    nr_pessoas_vinculadas_9 = pessoas_vinculadas_9.count()
    nr_pessoas_vinculadas_10 = pessoas_vinculadas_10.count()
    nr_pessoas_vinculadas_11 = pessoas_vinculadas_11.count()
    nr_pessoas_vinculadas_12 = pessoas_vinculadas_12.count()
    nr_pessoas_vinculadas_13 = pessoas_vinculadas_13.count()
    nr_pessoas_vinculadas_14 = pessoas_vinculadas_14.count()
    nr_pessoas_vinculadas_15 = pessoas_vinculadas_15.count()
    nr_pessoas_vinculadas = nr_pessoas_vinculadas_1 + nr_pessoas_vinculadas_2 + nr_pessoas_vinculadas_3 + nr_pessoas_vinculadas_4 + nr_pessoas_vinculadas_5 + nr_pessoas_vinculadas_6 + nr_pessoas_vinculadas_7 + nr_pessoas_vinculadas_8 + nr_pessoas_vinculadas_9 + nr_pessoas_vinculadas_10 + nr_pessoas_vinculadas_11 + nr_pessoas_vinculadas_12 + nr_pessoas_vinculadas_13 + nr_pessoas_vinculadas_14 + nr_pessoas_vinculadas_15

    linhas_extra_pag_1 = 20 - nr_pessoas_vinculadas_1
    loop_linhas_extra_pag_1 = range(1, linhas_extra_pag_1)
    linhas_extra_pag_2 = 20 - nr_pessoas_vinculadas_2
    loop_linhas_extra_pag_2 = range(1, linhas_extra_pag_2)
    linhas_extra_pag_3 = 20 - nr_pessoas_vinculadas_3
    loop_linhas_extra_pag_3 = range(1, linhas_extra_pag_3)
    linhas_extra_pag_4 = 20 - nr_pessoas_vinculadas_4
    loop_linhas_extra_pag_4 = range(1, linhas_extra_pag_4)
    linhas_extra_pag_5 = 20 - nr_pessoas_vinculadas_5
    loop_linhas_extra_pag_5 = range(1, linhas_extra_pag_5)
    linhas_extra_pag_6 = 20 - nr_pessoas_vinculadas_6
    loop_linhas_extra_pag_6 = range(1, linhas_extra_pag_6)
    linhas_extra_pag_7 = 20 - nr_pessoas_vinculadas_7
    loop_linhas_extra_pag_7 = range(1, linhas_extra_pag_7)
    linhas_extra_pag_8 = 20 - nr_pessoas_vinculadas_8
    loop_linhas_extra_pag_8 = range(1, linhas_extra_pag_8)
    linhas_extra_pag_9 = 20 - nr_pessoas_vinculadas_9
    loop_linhas_extra_pag_9 = range(1, linhas_extra_pag_9)
    linhas_extra_pag_10 = 20 - nr_pessoas_vinculadas_10
    loop_linhas_extra_pag_10 = range(1, linhas_extra_pag_10)
    linhas_extra_pag_11 = 20 - nr_pessoas_vinculadas_11
    loop_linhas_extra_pag_11 = range(1, linhas_extra_pag_11)
    linhas_extra_pag_12 = 20 - nr_pessoas_vinculadas_12
    loop_linhas_extra_pag_12 = range(1, linhas_extra_pag_12)
    linhas_extra_pag_13 = 20 - nr_pessoas_vinculadas_13
    loop_linhas_extra_pag_13 = range(1, linhas_extra_pag_13)
    linhas_extra_pag_14 = 20 - nr_pessoas_vinculadas_14
    loop_linhas_extra_pag_14 = range(1, linhas_extra_pag_14)
    linhas_extra_pag_15 = 20 - nr_pessoas_vinculadas_15
    loop_linhas_extra_pag_15 = range(1, linhas_extra_pag_15)

    if nr_pessoas_vinculadas <= 20:
        F1 = 1
        F2 = 0
        F3 = 0
        F4 = 0
        F5 = 0
        F6 = 0
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 1
    elif nr_pessoas_vinculadas > 20 and nr_pessoas_vinculadas <= 40:
        F1 = 1
        F2 = 1
        F3 = 0
        F4 = 0
        F5 = 0
        F6 = 0
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 2
    elif nr_pessoas_vinculadas > 40 and nr_pessoas_vinculadas <= 60:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 0
        F5 = 0
        F6 = 0
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 3
    elif nr_pessoas_vinculadas > 60 and nr_pessoas_vinculadas <= 80:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 0
        F6 = 0
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 4
    elif nr_pessoas_vinculadas > 80 and nr_pessoas_vinculadas <= 100:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 0
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 5
    elif nr_pessoas_vinculadas > 100 and nr_pessoas_vinculadas <= 120:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 6
    elif nr_pessoas_vinculadas > 120 and nr_pessoas_vinculadas <= 140:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 7
    elif nr_pessoas_vinculadas > 140 and nr_pessoas_vinculadas <= 160:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 8
    elif nr_pessoas_vinculadas > 160 and nr_pessoas_vinculadas <= 180:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 9
    elif nr_pessoas_vinculadas > 180 and nr_pessoas_vinculadas <= 200:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 1
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 10
    elif nr_pessoas_vinculadas > 200 and nr_pessoas_vinculadas <= 220:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 1
        F11 = 1
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 11
    elif nr_pessoas_vinculadas > 220 and nr_pessoas_vinculadas <= 240:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 1
        F11 = 1
        F12 = 1
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 12
    elif nr_pessoas_vinculadas > 240 and nr_pessoas_vinculadas <= 260:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 1
        F11 = 1
        F12 = 1
        F13 = 1
        F14 = 0
        F15 = 0
        total_pag = 13
    elif nr_pessoas_vinculadas > 260 and nr_pessoas_vinculadas <= 280:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 1
        F11 = 1
        F12 = 1
        F13 = 1
        F14 = 1
        F15 = 0
        total_pag = 14
    elif nr_pessoas_vinculadas > 280 and nr_pessoas_vinculadas <= 300:
        F1 = 1
        F2 = 1
        F3 = 1
        F4 = 1
        F5 = 1
        F6 = 1
        F7 = 1
        F8 = 1
        F9 = 1
        F10 = 1
        F11 = 1
        F12 = 1
        F13 = 1
        F14 = 1
        F15 = 1
        total_pag = 15
    else:
        F1 = 0
        F2 = 0
        F3 = 0
        F4 = 0
        F5 = 0
        F6 = 0
        F7 = 0
        F8 = 0
        F9 = 0
        F10 = 0
        F11 = 0
        F12 = 0
        F13 = 0
        F14 = 0
        F15 = 0
        total_pag = 0

    graus = GrausCredenciacoes.objects.all()

    dados = SOISDadosCredenciacao.objects.get(id=1)

    form = SOISDadosCredenciacaoForm(
        request.POST or None,
        request.FILES or None,
        instance=dados,
    )

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(
            request,
            "Dados de assinatura atualizados com sucesso!",
        )

        parametros = request.GET.urlencode()
        url_retorno = reverse(request.resolver_match.url_name)

        if parametros:
            url_retorno = f"{url_retorno}?{parametros}"

        return HttpResponseRedirect(url_retorno)

    context = {
        "graus": graus,
        "Nac": Nac,
        "Nato": Nato,
        "Ue": Ue,
        "form": form,
        "dados": dados,
        "feriados_anuais": feriados_anuais,
        "hoje": hoje,
        "data_c": data_c,
        "NN": NN,
        "OO": OO,
        "EE": EE,
        "pessoas_vinculadas_credenciacoes": pessoas_vinculadas_credenciacoes,
        "pessoas_vinculadas_1": pessoas_vinculadas_1,
        "pessoas_vinculadas_2": pessoas_vinculadas_2,
        "pessoas_vinculadas_3": pessoas_vinculadas_3,
        "pessoas_vinculadas_4": pessoas_vinculadas_4,
        "pessoas_vinculadas_5": pessoas_vinculadas_5,
        "pessoas_vinculadas_6": pessoas_vinculadas_6,
        "pessoas_vinculadas_7": pessoas_vinculadas_7,
        "pessoas_vinculadas_8": pessoas_vinculadas_8,
        "pessoas_vinculadas_9": pessoas_vinculadas_9,
        "pessoas_vinculadas_10": pessoas_vinculadas_10,
        "pessoas_vinculadas_11": pessoas_vinculadas_11,
        "pessoas_vinculadas_12": pessoas_vinculadas_12,
        "pessoas_vinculadas_13": pessoas_vinculadas_13,
        "pessoas_vinculadas_14": pessoas_vinculadas_14,
        "pessoas_vinculadas_15": pessoas_vinculadas_15,
        "nr_pessoas_vinculadas": nr_pessoas_vinculadas,
        "F1": F1,
        "F2": F2,
        "F3": F3,
        "F4": F4,
        "F5": F5,
        "F6": F6,
        "F7": F7,
        "F8": F8,
        "F9": F9,
        "F10": F10,
        "F11": F11,
        "F12": F12,
        "F13": F13,
        "F14": F14,
        "F15": F15,
        "total_pag": total_pag,
        "loop_linhas_extra_pag_1": loop_linhas_extra_pag_1,
        "loop_linhas_extra_pag_2": loop_linhas_extra_pag_2,
        "loop_linhas_extra_pag_3": loop_linhas_extra_pag_3,
        "loop_linhas_extra_pag_4": loop_linhas_extra_pag_4,
        "loop_linhas_extra_pag_5": loop_linhas_extra_pag_5,
        "loop_linhas_extra_pag_6": loop_linhas_extra_pag_6,
        "loop_linhas_extra_pag_7": loop_linhas_extra_pag_7,
        "loop_linhas_extra_pag_8": loop_linhas_extra_pag_8,
        "loop_linhas_extra_pag_9": loop_linhas_extra_pag_9,
        "loop_linhas_extra_pag_10": loop_linhas_extra_pag_10,
        "loop_linhas_extra_pag_11": loop_linhas_extra_pag_11,
        "loop_linhas_extra_pag_12": loop_linhas_extra_pag_12,
        "loop_linhas_extra_pag_13": loop_linhas_extra_pag_13,
        "loop_linhas_extra_pag_14": loop_linhas_extra_pag_14,
        "loop_linhas_extra_pag_15": loop_linhas_extra_pag_15,
    }

    return render(request, 'gestao/em/sois/credenciacoes/lista.html', context)


# ============================================================
# SOIS — PEDIDOS DE PARQUEAMENTO
# Colocar este bloco em:
# modulos/gestao/v_views/views_em_sois.py
# ============================================================

PARQUEAMENTO_TEMPLATE_BASE = "gestao/em/sois/pedido_parqueamento"

PARQUEAMENTO_SEPARADORES = {
    "global",
    "vinculados",
    "nao_vinculados",
    "formacao",
}


def _parqueamento_separador(request):
    separador = (
            request.GET.get("separador")
            or request.POST.get("separador")
            or "global"
    ).strip()

    if separador not in PARQUEAMENTO_SEPARADORES:
        separador = "global"

    return separador


def _parqueamento_formatar_numero(numero):
    if numero in (None, ""):
        return ""

    try:
        return f"{int(numero):03d}"
    except (TypeError, ValueError):
        return str(numero)


def _parqueamento_motivo_texto(pedido):
    if pedido.frequencia_curso:
        texto = "Frequência de Curso"

        if pedido.frequencia_curso_data_inicio:
            texto += f" — {pedido.frequencia_curso_data_inicio:%d/%m/%Y}"

        if pedido.frequencia_curso_data_fim:
            texto += f" a {pedido.frequencia_curso_data_fim:%d/%m/%Y}"

        return texto

    if pedido.colocacao_unidade:
        return "Colocação na Unidade"

    if pedido.diligencia:
        texto = "Diligência"

        if pedido.diligencia_data_inicio:
            texto += f" — {pedido.diligencia_data_inicio:%d/%m/%Y}"

        if pedido.diligencia_data_fim:
            texto += f" a {pedido.diligencia_data_fim:%d/%m/%Y}"

        return texto

    if pedido.outra_situacao:
        if pedido.outra_situacao_descricao:
            return f"Outra situação — {pedido.outra_situacao_descricao}"

        return "Outra situação"

    return ""


def _parqueamento_viaturas(pedido):
    viaturas = []

    for indice in range(1, 6):
        marca = getattr(pedido, f"viatura_{indice}_marca", None)
        matricula = getattr(pedido, f"viatura_{indice}_matricula", None)

        if marca or matricula:
            viaturas.append({
                "marca": marca or "",
                "matricula": matricula or "",
            })

    return viaturas


def _parqueamento_expirado(pedido, hoje=None):
    hoje = hoje or timezone.localdate()

    if (
            pedido.frequencia_curso
            and pedido.frequencia_curso_data_fim
            and pedido.frequencia_curso_data_fim < hoje
    ):
        return True

    if (
            pedido.diligencia
            and pedido.diligencia_data_fim
            and pedido.diligencia_data_fim < hoje
    ):
        return True

    return False


def _parqueamento_queryset_base():
    return (
        SOISPedidoParqueamento.objects
        .select_related(
            "user_interno",
            "user_interno__pessoa_vinculada",
            "user_interno__pessoa_vinculada_foto",
            "user_interno__pessoa_vinculada_contactos",
            "user_interno__pessoa_vinculada_identificacao",
            "user_interno__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user_interno__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "user_interno__pessoa_vinculada_carreira_qualificacao",
            "user_interno__pessoa_vinculada_carreira_qualificacao__arma_servico",
            "user_externo",
            "user_externo__posto_categoria_civil",
            "user_externo__pronome_tratamento",
        )
        .order_by("numero", "id")
    )


def _parqueamento_aplicar_separador(queryset, separador):
    if separador == "vinculados":
        return queryset.filter(user_interno__isnull=False)

    if separador == "nao_vinculados":
        return queryset.filter(user_externo__isnull=False)

    return queryset


def _parqueamento_aplicar_pesquisa(queryset, pesquisa):
    pesquisa = (pesquisa or "").strip()

    if not pesquisa:
        return queryset

    filtros = (
            Q(user_interno__username__icontains=pesquisa)
            | Q(user_interno__pessoa_vinculada__nome__icontains=pesquisa)
            | Q(user_interno__pessoa_vinculada__apelido_em_uso__icontains=pesquisa)
            | Q(user_externo__nim__icontains=pesquisa)
            | Q(user_externo__nome__icontains=pesquisa)
            | Q(user_externo__apelido_em_uso__icontains=pesquisa)
            | Q(viatura_1_marca__icontains=pesquisa)
            | Q(viatura_1_matricula__icontains=pesquisa)
            | Q(viatura_2_marca__icontains=pesquisa)
            | Q(viatura_2_matricula__icontains=pesquisa)
            | Q(viatura_3_marca__icontains=pesquisa)
            | Q(viatura_3_matricula__icontains=pesquisa)
            | Q(viatura_4_marca__icontains=pesquisa)
            | Q(viatura_4_matricula__icontains=pesquisa)
            | Q(viatura_5_marca__icontains=pesquisa)
            | Q(viatura_5_matricula__icontains=pesquisa)
            | Q(outra_situacao_descricao__icontains=pesquisa)
            | Q(infracao_1_observacoes__icontains=pesquisa)
            | Q(infracao_2_observacoes__icontains=pesquisa)
            | Q(infracao_3_observacoes__icontains=pesquisa)
            | Q(infracao_4_observacoes__icontains=pesquisa)
            | Q(infracao_5_observacoes__icontains=pesquisa)
            | Q(bloqueado_observacoes__icontains=pesquisa)
    )

    numero = pesquisa.strip()

    if numero.isdigit():
        filtros |= Q(numero=int(numero))

    return queryset.filter(filtros)


def _parqueamento_contexto_tabela(request):
    separador = _parqueamento_separador(request)
    pesquisa = request.GET.get("q", "").strip()
    hoje = timezone.localdate()

    if separador == "formacao":
        registos = (
            FormandosPerfil.objects
            .filter(
                cartao_parqueamento=True,
                cp_devolvido=False,
            )
            .select_related(
                "user",
                "user__pessoa_vinculada",
                "user__pessoa_vinculada_foto",
                "user__pessoa_vinculada_identificacao",
                "user__pessoa_vinculada_identificacao__posto_categoria_civil",
                "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
                "user__pessoa_vinculada_carreira_qualificacao",
                "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
                "user_nao_vinculado",
                "user_nao_vinculado__posto_categoria_civil",
            )
            .order_by(
                "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa",
                "numero_cartao",
            )
        )

        if pesquisa:
            registos = registos.filter(
                Q(user__username__icontains=pesquisa)
                | Q(user__pessoa_vinculada__nome__icontains=pesquisa)
                | Q(user_nao_vinculado__nim__icontains=pesquisa)
                | Q(user_nao_vinculado__nome__icontains=pesquisa)
                | Q(marca__icontains=pesquisa)
                | Q(matricula__icontains=pesquisa)
            )

        return {
            "separador": separador,
            "pesquisa": pesquisa,
            "registos": registos,
            "total": registos.count(),
            "hoje": hoje,
            "modo_formacao": True,
        }

    queryset = _parqueamento_queryset_base()
    queryset = _parqueamento_aplicar_separador(queryset, separador)
    queryset = _parqueamento_aplicar_pesquisa(queryset, pesquisa)

    registos = list(queryset)

    for pedido in registos:
        pedido.numero_formatado = _parqueamento_formatar_numero(pedido.numero)
        pedido.motivo_texto = _parqueamento_motivo_texto(pedido)
        pedido.viaturas_lista = _parqueamento_viaturas(pedido)
        pedido.expirado = _parqueamento_expirado(pedido, hoje)

    return {
        "separador": separador,
        "pesquisa": pesquisa,
        "registos": registos,
        "total": len(registos),
        "hoje": hoje,
        "modo_formacao": False,
    }


def _parqueamento_estilizar_formulario(form):
    campos_data = {
        "data",
        "frequencia_curso_data_inicio",
        "frequencia_curso_data_fim",
        "diligencia_data_inicio",
        "diligencia_data_fim",
        "infracao_1_data",
        "infracao_2_data",
        "infracao_3_data",
        "infracao_4_data",
        "infracao_5_data",
        "bloqueado_data_inicio",
        "bloqueado_data_fim",
    }

    campos_checkbox = {
        "frequencia_curso",
        "colocacao_unidade",
        "diligencia",
        "outra_situacao",
        "bloqueado",
        "imp_viatura_1_matricula",
        "imp_viatura_2_matricula",
        "imp_viatura_3_matricula",
        "imp_viatura_4_matricula",
        "imp_viatura_5_matricula",
    }

    for nome, campo in form.fields.items():
        widget = campo.widget
        classes = widget.attrs.get("class", "").split()

        if nome in campos_checkbox:
            if "parqueamento-checkbox" not in classes:
                classes.append("parqueamento-checkbox")
        else:
            if "form-control" not in classes:
                classes.append("form-control")

        if nome in campos_data:
            if "js-parqueamento-datepicker" not in classes:
                classes.append("js-parqueamento-datepicker")

            widget.attrs["autocomplete"] = "off"
            widget.attrs["placeholder"] = "dd/mm/aaaa"

        widget.attrs["class"] = " ".join(classes)

    return form


def _parqueamento_identificacao(pedido):
    if pedido.user_interno:
        pessoa = getattr(pedido.user_interno, "pessoa_vinculada", None)

        if pessoa:
            return pessoa.nim_posto_forma_arma_nome_completo

        return pedido.user_interno.username

    if pedido.user_externo:
        partes = [
            str(pedido.user_externo.nim or ""),
            str(pedido.user_externo.posto_categoria_civil or ""),
            str(pedido.user_externo.nome or ""),
        ]

        return " ".join(valor for valor in partes if valor).strip()

    return ""


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_pedido_parqueamento(request):
    contexto = _parqueamento_contexto_tabela(request)

    contexto.update({
        "total_global": SOISPedidoParqueamento.objects.count(),
        "total_vinculados": SOISPedidoParqueamento.objects.filter(
            user_interno__isnull=False
        ).count(),
        "total_nao_vinculados": SOISPedidoParqueamento.objects.filter(
            user_externo__isnull=False
        ).count(),
        "total_formacao": FormandosPerfil.objects.filter(
            cartao_parqueamento=True,
            cp_devolvido=False,
        ).count(),
    })

    return render(
        request,
        f"{PARQUEAMENTO_TEMPLATE_BASE}/index.html",
        contexto,
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_parqueamento_tabela(request):
    contexto = _parqueamento_contexto_tabela(request)

    template = (
        "_tabela_formacao.html"
        if contexto["modo_formacao"]
        else "_tabela_pedidos.html"
    )

    html = render_to_string(
        f"{PARQUEAMENTO_TEMPLATE_BASE}/partials/{template}",
        contexto,
        request=request,
    )

    return JsonResponse({
        "success": True,
        "html": html,
        "total": contexto["total"],
        "separador": contexto["separador"],
    })


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_parqueamento_modal_escolher_pessoa(request):
    tipo = request.GET.get("tipo", "vinculado").strip()

    if tipo not in {"vinculado", "nao_vinculado"}:
        tipo = "vinculado"

    if tipo == "vinculado":
        pessoas_com_pedido = (
            SOISPedidoParqueamento.objects
            .exclude(user_interno__isnull=True)
            .values_list("user_interno_id", flat=True)
        )

        pessoas = (
            PessoaVinculada.objects
            .filter(
                user__pessoa_vinculada__conta_administrativa=False,
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões",
                user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=[
                    "CCS",
                    "CompGE",
                    "BTm/CCS",
                    "BTm/CTm",
                    "BTm/CTmAp",
                ],
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=[
                    "Ativo",
                    "Adido",
                    "Adido Permanente",
                    "Soldado Recruta",
                ],
            )
            .exclude(user_id__in=pessoas_com_pedido)
            .select_related(
                "user",
                "user__pessoa_vinculada_identificacao",
                "user__pessoa_vinculada_identificacao__situacao_atual",
                "user__pessoa_vinculada_identificacao__posto_categoria_civil",
                "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
                "user__pessoa_vinculada_colocacao",
                "user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao",
                "user__pessoa_vinculada_colocacao__subunidade",
                "user__pessoa_vinculada_carreira_qualificacao",
                "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
            )
            .order_by(
                "user__pessoa_vinculada_identificacao__situacao_atual__ordem",
                "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa",
                "user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem",
            )
        )

    else:
        pessoas_com_pedido = (
            SOISPedidoParqueamento.objects
            .exclude(user_externo__isnull=True)
            .values_list("user_externo_id", flat=True)
        )

        pessoas = (
            PessoaNaoVinculada.objects
            .exclude(id__in=pessoas_com_pedido)
            .select_related(
                "posto_categoria_civil",
                "pronome_tratamento",
            )
            .order_by("nome")
        )

    html = render_to_string(
        f"{PARQUEAMENTO_TEMPLATE_BASE}/modals/_escolher_pessoa.html",
        {
            "tipo": tipo,
            "pessoas": pessoas,
        },
        request=request,
    )

    return JsonResponse({
        "success": True,
        "html": html,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_parqueamento_modal_formulario(
        request,
        tipo=None,
        pessoa_id=None,
        pk=None,
):
    pedido = None
    pessoa_vinculada = None
    pessoa_nao_vinculada = None

    if pk:
        pedido = get_object_or_404(SOISPedidoParqueamento, pk=pk)

        if pedido.user_interno:
            tipo = "vinculado"
            pessoa_vinculada = get_object_or_404(
                PessoaVinculada,
                user=pedido.user_interno,
            )
        elif pedido.user_externo:
            tipo = "nao_vinculado"
            pessoa_nao_vinculada = pedido.user_externo

    else:
        if tipo == "vinculado":
            pessoa_vinculada = get_object_or_404(
                PessoaVinculada,
                pk=pessoa_id,
            )
        elif tipo == "nao_vinculado":
            pessoa_nao_vinculada = get_object_or_404(
                PessoaNaoVinculada,
                pk=pessoa_id,
            )
        else:
            return JsonResponse(
                {
                    "success": False,
                    "message": "Tipo de pessoa inválido.",
                },
                status=400,
            )

    if request.method == "POST":
        form = _parqueamento_estilizar_formulario(
            SOISPedidoParqueamentoForm(
                request.POST,
                request.FILES,
                instance=pedido,
            )
        )

        if form.is_valid():
            try:
                with transaction.atomic():
                    instance = form.save(commit=False)

                    if tipo == "vinculado":
                        instance.user_interno = pessoa_vinculada.user
                        instance.user_externo = None
                    else:
                        instance.user_interno = None
                        instance.user_externo = pessoa_nao_vinculada

                    instance.full_clean()
                    instance.save()

                return JsonResponse({
                    "success": True,
                    "message": "Pedido de parqueamento guardado com sucesso.",
                })

            except Exception as erro:
                form.add_error(None, str(erro))

    else:
        form = _parqueamento_estilizar_formulario(
            SOISPedidoParqueamentoForm(instance=pedido)
        )

    html = render_to_string(
        f"{PARQUEAMENTO_TEMPLATE_BASE}/modals/_form.html",
        {
            "form": form,
            "pedido": pedido,
            "tipo": tipo,
            "pessoa_vinculada": pessoa_vinculada,
            "pessoa_nao_vinculada": pessoa_nao_vinculada,
            "pessoa_id": (
                pessoa_vinculada.pk
                if pessoa_vinculada
                else pessoa_nao_vinculada.pk
            ),
        },
        request=request,
    )

    return JsonResponse({
        "success": False,
        "html": html,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_parqueamento_apagar(request, pk):
    pedido = get_object_or_404(SOISPedidoParqueamento, pk=pk)

    if request.method == "POST":
        pedido.delete()

        return JsonResponse({
            "success": True,
            "message": "Pedido de parqueamento apagado com sucesso.",
        })

    pedido.numero_formatado = _parqueamento_formatar_numero(pedido.numero)
    pedido.identificacao = _parqueamento_identificacao(pedido)

    html = render_to_string(
        f"{PARQUEAMENTO_TEMPLATE_BASE}/modals/_apagar.html",
        {"pedido": pedido},
        request=request,
    )

    return JsonResponse({
        "success": False,
        "html": html,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_parqueamento_numeros_modal(request):
    numeros_atribuidos = set(
        SOISPedidoParqueamento.objects
        .exclude(numero__isnull=True)
        .exclude(numero=0)
        .values_list("numero", flat=True)
    )

    html = render_to_string(
        f"{PARQUEAMENTO_TEMPLATE_BASE}/modals/_numeros_atribuidos.html",
        {
            "numeros": range(1, 1000),
            "numeros_atribuidos": numeros_atribuidos,
        },
        request=request,
    )

    return JsonResponse({
        "success": True,
        "html": html,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_parqueamento_exportar_excel(request):
    separador = _parqueamento_separador(request)
    pesquisa = request.GET.get("q", "").strip()

    workbook = Workbook()
    worksheet = workbook.active

    if separador == "formacao":
        worksheet.title = "Secção Formação"

        registos = (
            FormandosPerfil.objects
            .filter(
                cartao_parqueamento=True,
                cp_devolvido=False,
            )
            .select_related(
                "user",
                "user__pessoa_vinculada",
                "user_nao_vinculado",
            )
            .order_by("numero_cartao")
        )

        if pesquisa:
            registos = registos.filter(
                Q(user__username__icontains=pesquisa)
                | Q(user__pessoa_vinculada__nome__icontains=pesquisa)
                | Q(user_nao_vinculado__nim__icontains=pesquisa)
                | Q(user_nao_vinculado__nome__icontains=pesquisa)
                | Q(marca__icontains=pesquisa)
                | Q(matricula__icontains=pesquisa)
            )

        cabecalhos = [
            "N.º Parqueamento",
            "NIM",
            "Identificação",
            "Motivo",
            "Marca",
            "Matrícula",
        ]

        linhas = []

        for formando in registos:
            numero = formando.numero_cartao
            numero_formatado = (
                f"F{int(numero):02d}"
                if numero not in (None, "")
                else ""
            )

            nim = ""
            identificacao = ""

            if formando.user:
                nim = formando.user.username
                pessoa = getattr(formando.user, "pessoa_vinculada", None)

                if pessoa:
                    identificacao = (
                        pessoa.nim_posto_forma_arma_nome_completo
                    )

            elif formando.user_nao_vinculado:
                nim = formando.user_nao_vinculado.nim or ""
                identificacao = formando.user_nao_vinculado.nome or ""

            linhas.append([
                numero_formatado,
                nim,
                identificacao,
                "Frequência de Curso",
                formando.marca or "",
                formando.matricula or "",
            ])

    else:
        registos = _parqueamento_queryset_base()
        registos = _parqueamento_aplicar_separador(registos, separador)
        registos = _parqueamento_aplicar_pesquisa(registos, pesquisa)

        titulos = {
            "global": "Global",
            "vinculados": "Vinculados",
            "nao_vinculados": "Não Vinculados",
        }

        worksheet.title = titulos.get(separador, "Parqueamento")

        cabecalhos = [
            "N.º Parqueamento",
            "Tipo",
            "NIM",
            "Identificação",
            "Contacto",
            "Data do Pedido",
            "Motivo",
            "Viatura 1",
            "Viatura 2",
            "Viatura 3",
            "Viatura 4",
            "Viatura 5",
            "Bloqueado",
            "Início Bloqueio",
            "Fim Bloqueio",
            "Observações Bloqueio",
        ]

        linhas = []

        for pedido in registos:
            tipo_pessoa = ""
            nim = ""
            identificacao = ""
            contacto = ""

            if pedido.user_interno:
                tipo_pessoa = "Vinculado"
                nim = pedido.user_interno.username

                pessoa = getattr(
                    pedido.user_interno,
                    "pessoa_vinculada",
                    None,
                )

                if pessoa:
                    identificacao = (
                        pessoa.nim_posto_forma_arma_nome_completo
                    )

                contactos = getattr(
                    pedido.user_interno,
                    "pessoa_vinculada_contactos",
                    None,
                )

                if contactos:
                    contacto = " / ".join(
                        valor
                        for valor in [
                            contactos.numero_telemovel,
                            contactos.numero_telefone,
                        ]
                        if valor
                    )

            elif pedido.user_externo:
                tipo_pessoa = "Não Vinculado"
                nim = pedido.user_externo.nim or ""
                identificacao = pedido.user_externo.nome or ""

            viaturas = []

            for indice in range(1, 6):
                marca = getattr(pedido, f"viatura_{indice}_marca", "") or ""
                matricula = getattr(
                    pedido,
                    f"viatura_{indice}_matricula",
                    "",
                ) or ""

                viaturas.append(
                    " ".join(
                        valor
                        for valor in [marca, matricula]
                        if valor
                    )
                )

            linhas.append([
                _parqueamento_formatar_numero(pedido.numero),
                tipo_pessoa,
                nim,
                identificacao,
                contacto,
                pedido.data,
                _parqueamento_motivo_texto(pedido),
                *viaturas,
                "Sim" if pedido.bloqueado else "Não",
                pedido.bloqueado_data_inicio,
                pedido.bloqueado_data_fim,
                pedido.bloqueado_observacoes or "",
            ])

    preenchimento_cabecalho = PatternFill(
        fill_type="solid",
        fgColor="2F4050",
    )
    preenchimento_alternado = PatternFill(
        fill_type="solid",
        fgColor="F4F7F9",
    )
    fonte_cabecalho = Font(
        color="FFFFFF",
        bold=True,
        size=10,
    )
    lado_borda = Side(
        style="thin",
        color="D7DDE2",
    )
    borda = Border(
        left=lado_borda,
        right=lado_borda,
        top=lado_borda,
        bottom=lado_borda,
    )

    worksheet.append(cabecalhos)

    for numero_coluna, titulo in enumerate(cabecalhos, start=1):
        celula = worksheet.cell(row=1, column=numero_coluna)
        celula.value = titulo
        celula.fill = preenchimento_cabecalho
        celula.font = fonte_cabecalho
        celula.border = borda
        celula.alignment = Alignment(
            horizontal="center",
            vertical="center",
            wrap_text=True,
        )

    worksheet.row_dimensions[1].height = 30

    for numero_linha, linha in enumerate(linhas, start=2):
        worksheet.append(linha)

        for numero_coluna in range(1, len(cabecalhos) + 1):
            celula = worksheet.cell(
                row=numero_linha,
                column=numero_coluna,
            )
            celula.border = borda
            celula.alignment = Alignment(
                vertical="center",
                wrap_text=True,
            )

            if numero_linha % 2 == 0:
                celula.fill = preenchimento_alternado

    for numero_coluna in range(1, len(cabecalhos) + 1):
        worksheet.column_dimensions[
            get_column_letter(numero_coluna)
        ].width = 22

    worksheet.column_dimensions["D"].width = 45
    worksheet.column_dimensions["G"].width = 38
    worksheet.freeze_panes = "A2"
    worksheet.auto_filter.ref = worksheet.dimensions
    worksheet.sheet_view.showGridLines = False

    nome_ficheiro = f"pedidos_parqueamento_{separador}.xlsx"

    response = HttpResponse(
        content_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )
    )
    response["Content-Disposition"] = (
        f"attachment; filename*=UTF-8''{quote(nome_ficheiro)}"
    )

    workbook.save(response)

    return response


def _primeiro_ultimo_nome(nome):
    partes = (nome or "").split()
    if len(partes) < 2:
        return " ".join(partes)
    return f"{partes[0]} {partes[-1]}"


def _viaturas_selecionadas(pedido):
    viaturas = []
    for numero in range(1, 6):
        if getattr(pedido, f"imp_viatura_{numero}_matricula", False):
            viaturas.append({
                "marca": getattr(pedido, f"viatura_{numero}_marca", ""),
                "matricula": getattr(pedido, f"viatura_{numero}_matricula", ""),
            })
    return viaturas


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_pedido_parqueamento_vinculado_imprimir(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    hoje = timezone.now().date()
    vinculado = 1
    pedido = get_object_or_404(SOISPedidoParqueamento, id=pkk, user_interno_id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)

    form = SOISPedidoParqueamentoForm(request.POST or None, request.FILES or None, instance=pedido)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Atualizado!')
        return HttpResponseRedirect(
            reverse("em_sois_pedido_parqueamento_vinculado_imprimir", kwargs={'pk': pk, 'pkk': pkk}))

    context = {
        "feriados_anuais": feriados_anuais,
        "vinculado": vinculado,
        "pedido": pedido,
        "pessoa_vinculada": pessoa_vinculada,
        "hoje": hoje,
        "nome_distico": _primeiro_ultimo_nome(pessoa_vinculada.nome),
        "viaturas_selecionadas": _viaturas_selecionadas(pedido),
        "form": form,
    }

    return render(request, 'gestao/em/sois/pedido_parqueamento/pedido_vinculados.html', context)


@login_required(login_url="/login/")
@user_passes_test(
    admin_em_sois_sarg_ois,
    login_url="/acesso_negado/",
)
def em_sois_pedido_parqueamento_nao_vinculado_imprimir(
        request,
        pk=None,
        pkk=None,
):
    feriados_anuais = FeriadosGlobal.objects.all()
    hoje = timezone.now().date()
    nao_vinculado = 1

    pedido = get_object_or_404(
        SOISPedidoParqueamento,
        id=pkk,
        user_externo_id=pk,
    )

    pessoa_nao_vinculada = get_object_or_404(
        PessoaNaoVinculada,
        id=pk,
    )

    form = SOISPedidoParqueamentoForm(
        request.POST or None,
        request.FILES or None,
        instance=pedido,
    )

    if request.method == "POST" and form.is_valid():
        instance = form.save(commit=False)
        instance.save()

        messages.success(
            request,
            "Atualizado!",
        )

        return HttpResponseRedirect(
            reverse(
                "em_sois_pedido_parqueamento_nao_vinculado_imprimir",
                kwargs={
                    "pk": pk,
                    "pkk": pkk,
                },
            )
        )

    descricao = (
            pedido.outra_situacao_descricao
            or ""
    ).strip()

    cartao_inem = "INEM" in descricao.upper()

    categoria_militar = getattr(
        pessoa_nao_vinculada,
        "categoria_militar",
        None,
    )

    categoria_extenso = getattr(
        categoria_militar,
        "extenso",
        "",
    )

    situacao_geral = getattr(
        pessoa_nao_vinculada,
        "situacao_geral",
        None,
    )

    situacao_geral_texto = getattr(
        situacao_geral,
        "situacao_geral",
        "",
    )

    if cartao_inem:
        cor_cartao = "#bd9bff"

    elif categoria_extenso == "Oficial":
        cor_cartao = "rgba(237, 28, 36, 1)"

    elif categoria_extenso == "Sargento":
        cor_cartao = "rgba(35, 177, 77, 1)"

    elif categoria_extenso == "Praça":
        cor_cartao = "rgba(254, 241, 0, 1)"

    elif situacao_geral_texto == "Civil":
        cor_cartao = "rgba(255, 255, 255, 1)"

    else:
        cor_cartao = "rgba(255, 255, 255, 1)"

    context = {
        "feriados_anuais": feriados_anuais,
        "nao_vinculado": nao_vinculado,
        "pedido": pedido,
        "pessoa_nao_vinculada": pessoa_nao_vinculada,
        "hoje": hoje,
        "nome_distico": _primeiro_ultimo_nome(pessoa_nao_vinculada.nome),
        "viaturas_selecionadas": _viaturas_selecionadas(pedido),
        "form": form,
        "cartao_inem": cartao_inem,
        "cor_cartao": cor_cartao,
    }

    return render(
        request,
        (
            "gestao/em/sois/pedido_parqueamento/"
            "pedido_nao_vinculados.html"
        ),
        context,
    )


from urllib.parse import quote

from django.http import HttpResponse, JsonResponse

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

CORRESPONDENCIA_POR_PAGINA = 50
CORRESPONDENCIA_TEMPLATE = "gestao/em/sois/registo_correspondencia"


def _sois_correspondencia_form(form):
    campos_data = {"data", "data_correspondencia"}

    for nome, campo in form.fields.items():
        widget = campo.widget
        classes = widget.attrs.get("class", "").split()

        if "form-control" not in classes:
            classes.append("form-control")

        if nome in campos_data:
            if "js-corr-datepicker" not in classes:
                classes.append("js-corr-datepicker")
            widget.input_type = "text"
            widget.attrs["autocomplete"] = "off"
            widget.attrs["placeholder"] = "dd/mm/aaaa"

        widget.attrs["class"] = " ".join(classes)

    return form


def _sois_correspondencia_ano(request):
    ano_atual = date.today().year
    valor = request.GET.get("ano") or request.POST.get("ano") or ano_atual

    try:
        ano = int(valor)
    except (TypeError, ValueError):
        ano = ano_atual

    return max(2000, min(ano, ano_atual + 20))


def _sois_correspondencia_queryset(tipo, ano, pesquisa=""):
    queryset = (
        SOISRegistoCorrespondencia.objects
        .filter(tipo=tipo, data__year=ano)
        .only(
            "id", "tipo", "numero", "numero_gesdoc", "data", "assunto",
            "remetente", "classificacao_seguranca", "numero_correspondencia",
            "data_correspondencia", "processo", "destino", "recepcao",
            "observacoes",
        )
        .order_by("-data", "-id")
    )

    pesquisa = (pesquisa or "").strip()

    if pesquisa:
        queryset = queryset.filter(
            Q(numero__icontains=pesquisa)
            | Q(numero_gesdoc__icontains=pesquisa)
            | Q(assunto__icontains=pesquisa)
            | Q(remetente__icontains=pesquisa)
            | Q(classificacao_seguranca__icontains=pesquisa)
            | Q(numero_correspondencia__icontains=pesquisa)
            | Q(processo__icontains=pesquisa)
            | Q(destino__icontains=pesquisa)
            | Q(recepcao__icontains=pesquisa)
            | Q(observacoes__icontains=pesquisa)
        )

    return queryset


def _sois_correspondencia_contexto(request):
    ano = _sois_correspondencia_ano(request)
    pesquisa = request.GET.get("q", "")

    paginator_entradas = Paginator(
        _sois_correspondencia_queryset("Entrada", ano, pesquisa),
        CORRESPONDENCIA_POR_PAGINA,
    )
    paginator_saidas = Paginator(
        _sois_correspondencia_queryset("Saída", ano, pesquisa),
        CORRESPONDENCIA_POR_PAGINA,
    )

    return {
        "ano_escolhido": ano,
        "pagina_entradas": paginator_entradas.get_page(
            request.GET.get("entrada_page", 1)
        ),
        "pagina_saidas": paginator_saidas.get_page(
            request.GET.get("saida_page", 1)
        ),
        "total_entradas": paginator_entradas.count,
        "total_saidas": paginator_saidas.count,
    }


@login_required(login_url="/login/")
def em_sois_registo_correspondencia(request):
    contexto = _sois_correspondencia_contexto(request)
    ano_atual = date.today().year
    contexto["anos"] = range(ano_atual + 10, 2020, -1)

    return render(
        request,
        f"{CORRESPONDENCIA_TEMPLATE}/index.html",
        contexto,
    )


@login_required(login_url="/login/")
def em_sois_registo_correspondencia_tabelas(request):
    contexto = _sois_correspondencia_contexto(request)

    html = render_to_string(
        f"{CORRESPONDENCIA_TEMPLATE}/partials/_tabelas.html",
        contexto,
        request=request,
    )

    return JsonResponse({
        "success": True,
        "html": html,
        "total_entradas": contexto["total_entradas"],
        "total_saidas": contexto["total_saidas"],
    })


@login_required(login_url="/login/")
def em_sois_registo_correspondencia_adicionar(request):
    if request.method == "POST":
        form = _sois_correspondencia_form(
            SOISRegistoCorrespondenciaForm(request.POST)
        )
        if form.is_valid():
            form.save()
            return JsonResponse({
                "success": True,
                "message": "Registo adicionado com sucesso.",
            })
    else:
        form = _sois_correspondencia_form(
            SOISRegistoCorrespondenciaForm()
        )

    html = render_to_string(
        f"{CORRESPONDENCIA_TEMPLATE}/modals/_form.html",
        {"form": form, "registo": None},
        request=request,
    )
    return JsonResponse({"success": False, "html": html})


@login_required(login_url="/login/")
def em_sois_registo_correspondencia_editar(request, pk):
    registo = get_object_or_404(SOISRegistoCorrespondencia, pk=pk)

    if request.method == "POST":
        form = _sois_correspondencia_form(
            SOISRegistoCorrespondenciaForm(
                request.POST,
                instance=registo,
            )
        )
        if form.is_valid():
            form.save()
            return JsonResponse({
                "success": True,
                "message": "Registo atualizado com sucesso.",
            })
    else:
        form = _sois_correspondencia_form(
            SOISRegistoCorrespondenciaForm(instance=registo)
        )

    html = render_to_string(
        f"{CORRESPONDENCIA_TEMPLATE}/modals/_form.html",
        {"form": form, "registo": registo},
        request=request,
    )
    return JsonResponse({"success": False, "html": html})


@login_required(login_url="/login/")
def em_sois_registo_correspondencia_apagar(request, pk):
    registo = get_object_or_404(SOISRegistoCorrespondencia, pk=pk)

    if request.method == "POST":
        registo.delete()
        return JsonResponse({
            "success": True,
            "message": "Registo apagado com sucesso.",
        })

    html = render_to_string(
        f"{CORRESPONDENCIA_TEMPLATE}/modals/_apagar.html",
        {"registo": registo},
        request=request,
    )
    return JsonResponse({"success": False, "html": html})


@login_required(login_url="/login/")
def em_sois_registo_correspondencia_exportar_excel(request):
    """
    Exporta para Excel todos os registos correspondentes aos filtros atuais.

    Filtros considerados:
    - Ano selecionado;
    - Pesquisa rápida;
    - Tipo ativo: Entrada ou Saída.

    A exportação inclui todos os resultados filtrados,
    independentemente da página atualmente apresentada.
    """

    ano = _sois_correspondencia_ano(request)
    pesquisa = request.GET.get("q", "").strip()
    tipo = request.GET.get("tipo", "Entrada").strip()

    if tipo not in ["Entrada", "Saída"]:
        tipo = "Entrada"

    registos = _sois_correspondencia_queryset(
        tipo=tipo,
        ano=ano,
        pesquisa=pesquisa,
    )

    workbook = Workbook()
    worksheet = workbook.active

    titulo_folha = "Entradas" if tipo == "Entrada" else "Saídas"
    worksheet.title = titulo_folha

    # ============================================================
    # CORES E ESTILOS
    # ============================================================

    cor_cabecalho = "2F4050"
    cor_cabecalho_texto = "FFFFFF"
    cor_linha_alternada = "F4F7F9"
    cor_borda = "D7DDE2"

    preenchimento_cabecalho = PatternFill(
        fill_type="solid",
        fgColor=cor_cabecalho,
    )

    preenchimento_alternado = PatternFill(
        fill_type="solid",
        fgColor=cor_linha_alternada,
    )

    fonte_cabecalho = Font(
        color=cor_cabecalho_texto,
        bold=True,
        size=10,
    )

    alinhamento_cabecalho = Alignment(
        horizontal="center",
        vertical="center",
        wrap_text=True,
    )

    alinhamento_celula = Alignment(
        vertical="center",
        wrap_text=True,
    )

    lado_borda = Side(
        style="thin",
        color=cor_borda,
    )

    borda_celula = Border(
        left=lado_borda,
        right=lado_borda,
        top=lado_borda,
        bottom=lado_borda,
    )

    # ============================================================
    # CABEÇALHOS
    # ============================================================

    cabecalhos = [
        "N.º",
        "Data",
        "Assunto",
        "Remetente",
        "Classificação de Segurança",
    ]

    if tipo == "Entrada":
        cabecalhos.append("N.º GesDoc")

    cabecalhos.extend([
        "N.º Correspondência",
        "Data Correspondência",
        "Processo",
        "Destino",
        "Receção",
        "Observações",
    ])

    worksheet.append(cabecalhos)

    for coluna, cabecalho in enumerate(cabecalhos, start=1):
        celula = worksheet.cell(row=1, column=coluna)

        celula.value = cabecalho
        celula.fill = preenchimento_cabecalho
        celula.font = fonte_cabecalho
        celula.alignment = alinhamento_cabecalho
        celula.border = borda_celula

    worksheet.row_dimensions[1].height = 32

    # ============================================================
    # DADOS
    # ============================================================

    for indice, registo in enumerate(registos, start=2):
        linha = [
            registo.numero or "",
            registo.data,
            registo.assunto or "",
            registo.remetente or "",
            registo.classificacao_seguranca or "",
        ]

        if tipo == "Entrada":
            linha.append(registo.numero_gesdoc or "")

        linha.extend([
            registo.numero_correspondencia or "",
            registo.data_correspondencia,
            registo.processo or "",
            registo.destino or "",
            registo.recepcao or "",
            registo.observacoes or "",
        ])

        worksheet.append(linha)

        for coluna in range(1, len(cabecalhos) + 1):
            celula = worksheet.cell(
                row=indice,
                column=coluna,
            )

            celula.alignment = alinhamento_celula
            celula.border = borda_celula

            if indice % 2 == 0:
                celula.fill = preenchimento_alternado

        # Formatação do campo Data
        worksheet.cell(
            row=indice,
            column=2,
        ).number_format = "dd/mm/yyyy"

        # A posição da Data Correspondência depende da existência
        # da coluna N.º GesDoc.
        coluna_data_correspondencia = 8 if tipo == "Entrada" else 7

        worksheet.cell(
            row=indice,
            column=coluna_data_correspondencia,
        ).number_format = "dd/mm/yyyy"

    # ============================================================
    # LARGURAS DAS COLUNAS
    # ============================================================

    if tipo == "Entrada":
        larguras = {
            1: 12,  # N.º
            2: 13,  # Data
            3: 42,  # Assunto
            4: 30,  # Remetente
            5: 25,  # Classificação
            6: 17,  # GesDoc
            7: 20,  # N.º Correspondência
            8: 18,  # Data Correspondência
            9: 18,  # Processo
            10: 30,  # Destino
            11: 20,  # Receção
            12: 45,  # Observações
        }
    else:
        larguras = {
            1: 12,
            2: 13,
            3: 42,
            4: 30,
            5: 25,
            6: 20,
            7: 18,
            8: 18,
            9: 30,
            10: 20,
            11: 45,
        }

    for numero_coluna, largura in larguras.items():
        letra_coluna = get_column_letter(numero_coluna)
        worksheet.column_dimensions[letra_coluna].width = largura

    # ============================================================
    # CONFIGURAÇÕES DA FOLHA
    # ============================================================

    worksheet.freeze_panes = "A2"
    worksheet.auto_filter.ref = worksheet.dimensions
    worksheet.sheet_view.showGridLines = False

    worksheet.page_setup.orientation = "landscape"
    worksheet.page_setup.fitToWidth = 1
    worksheet.page_setup.fitToHeight = 0

    worksheet.sheet_properties.pageSetUpPr.fitToPage = True

    worksheet.oddHeader.center.text = (
        f"Registo de Correspondência SOIS - {titulo_folha} - {ano}"
    )

    worksheet.oddFooter.center.text = "Página &P de &N"

    # ============================================================
    # RESPOSTA HTTP
    # ============================================================

    tipo_nome_ficheiro = "entradas" if tipo == "Entrada" else "saidas"

    nome_ficheiro = (
        f"registo_correspondencia_"
        f"{tipo_nome_ficheiro}_"
        f"{ano}.xlsx"
    )

    response = HttpResponse(
        content_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )
    )

    response["Content-Disposition"] = (
        f"attachment; filename*=UTF-8''{quote(nome_ficheiro)}"
    )

    workbook.save(response)

    return response


# EFM
@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_efm, login_url='/acesso_negado/')
def em_sois_efm(request):
    return render(request, 'gestao/em/sois/efm/index.html')


# COLETIVO

# EFM - PAFs - Lista - Ano Atual

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.http import JsonResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST
from django.contrib.auth.models import User
from django.db.models import Exists
from django.template.loader import render_to_string
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from types import SimpleNamespace
from django.utils import timezone
from django.db.models import Q
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render


def _get_ano_semestre(request):
    ano_raw = (request.GET.get("ano") or "").strip()
    semestre_raw = (request.GET.get("semestre") or "").strip()

    ano_atual = timezone.now().year
    ano_default = ano_atual
    semestre_default = "1"

    try:
        ano = int(ano_raw) if ano_raw.isdigit() else ano_default
    except Exception:
        ano = ano_default

    if semestre_raw not in ("1", "2"):
        semestre = semestre_default
    else:
        semestre = semestre_raw

    # guardamos como string no filtro porque o model é CharField
    return str(ano), semestre


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_efm, login_url='/acesso_negado/')
@require_GET
def em_sois_efm_paf_modal_verificacao(request):
    # ano/semestre vêm do filtro atual da página
    ano = (request.GET.get("ano") or "").strip()
    semestre = (request.GET.get("semestre") or "").strip()

    if not ano.isdigit():
        ano = str(timezone.now().year)
    if semestre not in ("1", "2"):
        semestre = "1"

    # ✅ Subquery Exists: diz se há PAF para este user no ano/semestre
    paf_exists = PessoaVinculadaGestaoPAF.objects.filter(
        user_id=OuterRef("pk"),
        ano=ano,
        semestre=semestre,
    )

    # ✅ MESMOS FILTROS DO FORM
    militares = (
        User.objects
        .filter(
            pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
            pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Militar",
            pessoa_vinculada_identificacao__em_formacao=False,
            pessoa_vinculada_colocacao__subunidade__isnull=False,
            pessoa_vinculada__conta_administrativa=False,
        )
        .select_related(
            "pessoa_vinculada",
            "pessoa_vinculada_foto",
            "pessoa_vinculada_identificacao",
            "pessoa_vinculada_colocacao__subunidade",
        )
        .annotate(tem_paf=Exists(paf_exists))
        .order_by("pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
        .distinct()
    )

    html = render_to_string(
        "gestao/em/sois/efm/paf/partials/_modal_verificacao.html",
        {
            "militares": militares,
            "ano": ano,
            "semestre": semestre,
        },
        request=request
    )
    return JsonResponse({"ok": True, "html": html})


def _map_situacao_diaria_atual(user_ids, ref_dt=None):
    """
    Devolve dict {user_id: SimpleNamespace(...)} com a situação diária ATUAL de cada user.
    1 query, sem loops pesados no template.
    """
    if not user_ids:
        return {}

    if ref_dt is None:
        ref_dt = timezone.now()

    # Nota: usei anulado/transitar porque é o que usas noutros pontos.
    qs = (
        PessoaVinculadaSituacaoDiariaIndividual.objects
        .filter(
            user_id__in=user_ids,
            data_hora_inicio__lte=ref_dt,
            data_hora_fim__gte=ref_dt,
            anulado=False,
            transitar=False,
        )
        .select_related("situacao_diaria")
        .order_by("user_id", "-data_hora_inicio")  # mais recente primeiro por user
    )

    mapa = {}
    for s in qs:
        # como está ordenado por user e depois -data_hora_inicio,
        # a primeira ocorrência por user é a "mais recente"
        if s.user_id in mapa:
            continue

        sd = s.situacao_diaria
        mapa[s.user_id] = SimpleNamespace(
            situacao=getattr(sd, "situacao", "") or "",
            tipo=getattr(sd, "tipo", "") or "",
            abreviatura=getattr(sd, "abreviatura", "") or "",
            presente=bool(getattr(sd, "presente", False)),
            periodo=f"De: {timezone.localtime(s.data_hora_inicio).strftime('%d/%m/%Y %H:%M')} "
                    f"até {timezone.localtime(s.data_hora_fim).strftime('%d/%m/%Y %H:%M')}",
            observacoes=getattr(s, "observacoes", "") or "",
        )

    return mapa


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_efm, login_url='/acesso_negado/')
def em_sois_efm_paf(request):
    # filtros ano/semestre (mantém o teu padrão)
    ano = request.GET.get("ano")
    semestre = request.GET.get("semestre")

    ano_atual = timezone.now().year
    anos = list(range(2020, ano_atual + 10 + 1))

    if not ano or not str(ano).isdigit():
        ano = ano_atual
    else:
        ano = int(ano)

    if semestre not in ["1", "2"]:
        semestre = "1"

    # lista PAFs para aquele ano/semestre
    pafs = (
        PessoaVinculadaGestaoPAF.objects
        .filter(ano=str(ano), semestre=str(semestre))
        .select_related(
            "user",
            "user__pessoa_vinculada",
            "user__pessoa_vinculada_foto",
            "user__pessoa_vinculada_colocacao__subunidade",
        )
        .order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
    )

    # ✅ mapa de situação diária atual para os users desta lista
    user_ids = list(pafs.values_list("user_id", flat=True))
    situacoes_map = _map_situacao_diaria_atual(user_ids=user_ids, ref_dt=timezone.now())

    # ✅ attach direto ao objeto (template fica simples e rápido)
    for paf in pafs:
        paf.situacao_diaria_atual = situacoes_map.get(paf.user_id)

    context = {
        "anos": anos,
        "ano": ano,
        "semestre": semestre,
        "pafs": pafs,
    }
    return render(request, "gestao/em/sois/efm/paf/lista.html", context)


# -------- MODAL: CRIAR (GET form) --------
@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_efm, login_url='/acesso_negado/')
@require_GET
def em_sois_efm_paf_modal_criar(request):
    ano = (request.GET.get("ano") or "").strip()
    semestre = (request.GET.get("semestre") or "").strip()
    user_id = (request.GET.get("user_id") or "").strip()

    if not ano.isdigit():
        ano = str(timezone.now().year)
    if semestre not in ("1", "2"):
        semestre = "1"

    initial = {"ano": ano, "semestre": semestre}

    if user_id.isdigit():
        initial["user"] = int(user_id)

    form = PessoaVinculadaGestaoPAFForm(initial=initial)

    html = render_to_string(
        "gestao/em/sois/efm/paf/partials/_modal_form.html",
        {
            "form": form,
            "titulo": "Adicionar PAF",
            "submit_url": reverse("em_sois_efm_paf_modal_criar_post"),
        },
        request=request
    )
    return JsonResponse({"ok": True, "html": html})


# -------- MODAL: CRIAR (POST) --------
@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_efm, login_url='/acesso_negado/')
@require_POST
@transaction.atomic
def em_sois_efm_paf_modal_criar_post(request):
    form = PessoaVinculadaGestaoPAFForm(request.POST)

    if not form.is_valid():
        html = render_to_string(
            "gestao/em/sois/efm/paf/partials/_modal_form.html",
            {"form": form, "titulo": "Adicionar PAF", "submit_url": reverse("em_sois_efm_paf_modal_criar_post")},
            request=request
        )
        return JsonResponse({"ok": False, "html": html}, status=400)

    paf = form.save()

    # Recarregar com select_related para render do row (evitar hits extra)
    paf = (
        PessoaVinculadaGestaoPAF.objects
        .select_related(
            "user",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
            "user__pessoa_vinculada_foto",
        )
        .get(pk=paf.pk)
    )

    row_html = render_to_string(
        "gestao/em/sois/efm/paf/partials/_row.html",
        {"paf": paf},
        request=request
    )

    return JsonResponse({"ok": True, "message": "PAF adicionada com sucesso!", "row_html": row_html})


# -------- MODAL: EDITAR (GET form) --------
@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_efm, login_url='/acesso_negado/')
@require_GET
def em_sois_efm_paf_modal_editar(request, pk):
    paf = get_object_or_404(PessoaVinculadaGestaoPAF, pk=pk)
    form = PessoaVinculadaGestaoPAFForm(instance=paf)

    html = render_to_string(
        "gestao/em/sois/efm/paf/partials/_modal_form.html",
        {"form": form, "titulo": "Editar PAF", "submit_url": reverse("em_sois_efm_paf_modal_editar_post", args=[pk])},
        request=request
    )
    return JsonResponse({"ok": True, "html": html})


# -------- MODAL: EDITAR (POST) --------
@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_efm, login_url='/acesso_negado/')
@require_POST
@transaction.atomic
def em_sois_efm_paf_modal_editar_post(request, pk):
    paf = get_object_or_404(PessoaVinculadaGestaoPAF, pk=pk)
    form = PessoaVinculadaGestaoPAFForm(request.POST, instance=paf)

    if not form.is_valid():
        html = render_to_string(
            "gestao/em/sois/efm/paf/partials/_modal_form.html",
            {"form": form, "titulo": "Editar PAF", "submit_url": reverse("em_sois_efm_paf_modal_editar_post", args=[pk])},
            request=request
        )
        return JsonResponse({"ok": False, "html": html}, status=400)

    paf = form.save()

    paf = (
        PessoaVinculadaGestaoPAF.objects
        .select_related(
            "user",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
            "user__pessoa_vinculada_foto",
        )
        .get(pk=paf.pk)
    )

    row_html = render_to_string(
        "gestao/em/sois/efm/paf/partials/_row.html",
        {"paf": paf},
        request=request
    )

    return JsonResponse({"ok": True, "message": "PAF editada com sucesso!", "row_html": row_html, "id": paf.id})


# EFM - PAFs - Lista - Ano Atual - Imprimir
@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_efm, login_url='/acesso_negado/')
def em_sois_efm_paf_imprimir(request):
    ano = request.GET.get('ano')

    if ano != '' and ano is not None and ano.isdigit():
        ano = int(ano)
    else:
        ano = int(timezone.now().year)

    semestre = request.GET.get('semestre')

    if semestre != '' and semestre is not None and semestre.isdigit():
        semestre = int(semestre)
    else:
        semestre = 1

    pessoas_vinculadas = PessoaVinculadaGestaoPAF.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") |
         Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") |
         Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")) &
        Q(ano=ano) & Q(semestre=semestre)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    context = {
        'ano': ano,
        'semestre': semestre,
        'pessoas_vinculadas': pessoas_vinculadas,
    }

    return render(request, 'gestao/em/sois/efm/paf/imprimir.html', context)


REQUERIMENTOS_TEMPLATE_BASE = "gestao/em/sois/requerimentos"


def _requerimentos_ano(request):
    ano_atual = timezone.localdate().year

    valor = (
            request.GET.get("ano")
            or request.POST.get("ano_filtro")
            or ano_atual
    )

    try:
        ano = int(valor)
    except (TypeError, ValueError):
        ano = ano_atual

    return max(2000, min(ano, ano_atual + 20))


def _requerimentos_queryset(ano, pesquisa=""):
    queryset = (
        SOISRequerimentos.objects
        .filter(ano=ano)
        .order_by("-numero", "-id")
    )

    pesquisa = (pesquisa or "").strip()

    if not pesquisa:
        return queryset

    filtros = (
            Q(finalidade__icontains=pesquisa)
            | Q(finalidade_outra__icontains=pesquisa)
            | Q(nome__icontains=pesquisa)
            | Q(nr_cc__icontains=pesquisa)
            | Q(observacoes__icontains=pesquisa)
    )

    if pesquisa.isdigit():
        filtros |= Q(numero=int(pesquisa))
        filtros |= Q(ano=int(pesquisa))

    return queryset.filter(filtros)


def _requerimentos_contexto_tabela(request):
    ano = _requerimentos_ano(request)
    pesquisa = request.GET.get("q", "").strip()
    requerimentos = _requerimentos_queryset(ano, pesquisa)

    return {
        "ano_escolhido": ano,
        "pesquisa": pesquisa,
        "requerimentos": requerimentos,
        "total_requerimentos": requerimentos.count(),
    }


def _requerimentos_proximo_numero(ano):
    ultimo_numero = (
        SOISRequerimentos.objects
        .filter(ano=ano)
        .aggregate(maior_numero=Max("numero"))
        .get("maior_numero")
    )

    return (ultimo_numero or 0) + 1


def _requerimentos_estilizar_formulario(form):
    campos_data = {
        "data",
    }

    campos_data_hora = {
        "data_hora_inicio",
        "data_hora_fim",
    }

    for nome, campo in form.fields.items():
        widget = campo.widget
        classes = widget.attrs.get("class", "").split()

        if "form-control" not in classes:
            classes.append("form-control")

        if nome in campos_data:
            if "js-requerimento-datepicker" not in classes:
                classes.append("js-requerimento-datepicker")

            widget.attrs["autocomplete"] = "off"
            widget.attrs["placeholder"] = "dd/mm/aaaa"

        if nome in campos_data_hora:
            if "js-requerimento-datetimepicker" not in classes:
                classes.append("js-requerimento-datetimepicker")

            widget.attrs["autocomplete"] = "off"
            widget.attrs["placeholder"] = "dd/mm/aaaa hh:mm"

        widget.attrs["class"] = " ".join(classes)

    return form


@login_required(login_url="/login/")
@user_passes_test(
    admin_em_sois_sarg_ois,
    login_url="/acesso_negado/",
)
def em_sois_requerimentos(request):
    contexto = _requerimentos_contexto_tabela(request)
    ano_atual = timezone.localdate().year

    contexto.update({
        "anos": range(ano_atual + 10, 2020, -1),
    })

    return render(
        request,
        f"{REQUERIMENTOS_TEMPLATE_BASE}/index.html",
        contexto,
    )


@login_required(login_url="/login/")
@user_passes_test(
    admin_em_sois_sarg_ois,
    login_url="/acesso_negado/",
)
def em_sois_requerimentos_tabela(request):
    contexto = _requerimentos_contexto_tabela(request)

    html = render_to_string(
        f"{REQUERIMENTOS_TEMPLATE_BASE}/partials/_tabela.html",
        contexto,
        request=request,
    )

    return JsonResponse({
        "success": True,
        "html": html,
        "total": contexto["total_requerimentos"],
        "ano": contexto["ano_escolhido"],
    })


@login_required(login_url="/login/")
@user_passes_test(
    admin_em_sois_sarg_ois,
    login_url="/acesso_negado/",
)
def em_sois_requerimentos_adicionar(request):
    ano = _requerimentos_ano(request)
    hoje = timezone.localdate()

    initial = {
        "numero": _requerimentos_proximo_numero(ano),
        "ano": ano,
        "data": hoje,
    }

    if request.method == "POST":
        form = _requerimentos_estilizar_formulario(
            SOISRequerimentosForm(request.POST)
        )

        if form.is_valid():
            requerimento = form.save()

            return JsonResponse({
                "success": True,
                "message": (
                    "Requerimento/Autorização "
                    "adicionado com sucesso."
                ),
                "id": requerimento.pk,
            })

    else:
        form = _requerimentos_estilizar_formulario(
            SOISRequerimentosForm(initial=initial)
        )

    html = render_to_string(
        f"{REQUERIMENTOS_TEMPLATE_BASE}/modals/_form.html",
        {
            "form": form,
            "requerimento": None,
            "ano_filtro": ano,
        },
        request=request,
    )

    return JsonResponse({
        "success": False,
        "html": html,
    })


@login_required(login_url="/login/")
@user_passes_test(
    admin_em_sois_sarg_ois,
    login_url="/acesso_negado/",
)
def em_sois_requerimentos_editar(request, pk):
    requerimento = get_object_or_404(
        SOISRequerimentos,
        pk=pk,
    )

    ano_filtro = _requerimentos_ano(request)

    if request.method == "POST":
        form = _requerimentos_estilizar_formulario(
            SOISRequerimentosForm(
                request.POST,
                instance=requerimento,
            )
        )

        if form.is_valid():
            form.save()

            return JsonResponse({
                "success": True,
                "message": (
                    "Requerimento/Autorização "
                    "atualizado com sucesso."
                ),
            })

    else:
        form = _requerimentos_estilizar_formulario(
            SOISRequerimentosForm(instance=requerimento)
        )

    html = render_to_string(
        f"{REQUERIMENTOS_TEMPLATE_BASE}/modals/_form.html",
        {
            "form": form,
            "requerimento": requerimento,
            "ano_filtro": ano_filtro,
        },
        request=request,
    )

    return JsonResponse({
        "success": False,
        "html": html,
    })


@login_required(login_url="/login/")
@user_passes_test(
    admin_em_sois_sarg_ois,
    login_url="/acesso_negado/",
)
def em_sois_requerimentos_apagar(request, pk):
    requerimento = get_object_or_404(
        SOISRequerimentos,
        pk=pk,
    )

    if request.method == "POST":
        requerimento.delete()

        return JsonResponse({
            "success": True,
            "message": (
                "Requerimento/Autorização "
                "apagado com sucesso."
            ),
        })

    html = render_to_string(
        f"{REQUERIMENTOS_TEMPLATE_BASE}/modals/_apagar.html",
        {
            "requerimento": requerimento,
        },
        request=request,
    )

    return JsonResponse({
        "success": False,
        "html": html,
    })


@login_required(login_url="/login/")
@user_passes_test(
    admin_em_sois_sarg_ois,
    login_url="/acesso_negado/",
)
def em_sois_requerimentos_termo_responsabilidade(
        request,
        pk,
):
    requerimento = get_object_or_404(
        SOISRequerimentos,
        pk=pk,
    )

    return render(
        request,
        (
            f"{REQUERIMENTOS_TEMPLATE_BASE}/"
            "termo_responsabilidade.html"
        ),
        {
            "requerimento": requerimento,
        },
    )


@login_required(login_url="/login/")
@user_passes_test(
    admin_em_sois_sarg_ois,
    login_url="/acesso_negado/",
)
def em_sois_requerimentos_exportar_excel(request):
    ano = _requerimentos_ano(request)
    pesquisa = request.GET.get("q", "").strip()
    requerimentos = _requerimentos_queryset(
        ano=ano,
        pesquisa=pesquisa,
    )

    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = f"Requerimentos {ano}"

    cabecalhos = [
        "N.º",
        "Ano",
        "Data",
        "Finalidade",
        "Outra finalidade",
        "Nome",
        "N.º CC",
        "Data/Hora Início",
        "Data/Hora Fim",
        "Observações",
    ]

    cor_cabecalho = "2F4050"
    cor_texto_cabecalho = "FFFFFF"
    cor_alternada = "F4F7F9"
    cor_borda = "D7DDE2"

    preenchimento_cabecalho = PatternFill(
        fill_type="solid",
        fgColor=cor_cabecalho,
    )
    preenchimento_alternado = PatternFill(
        fill_type="solid",
        fgColor=cor_alternada,
    )
    fonte_cabecalho = Font(
        color=cor_texto_cabecalho,
        bold=True,
        size=10,
    )
    lado_borda = Side(
        style="thin",
        color=cor_borda,
    )
    borda = Border(
        left=lado_borda,
        right=lado_borda,
        top=lado_borda,
        bottom=lado_borda,
    )

    worksheet.append(cabecalhos)

    for coluna, titulo in enumerate(
            cabecalhos,
            start=1,
    ):
        celula = worksheet.cell(
            row=1,
            column=coluna,
        )
        celula.value = titulo
        celula.fill = preenchimento_cabecalho
        celula.font = fonte_cabecalho
        celula.border = borda
        celula.alignment = Alignment(
            horizontal="center",
            vertical="center",
            wrap_text=True,
        )

    worksheet.row_dimensions[1].height = 30

    for linha_numero, requerimento in enumerate(
            requerimentos,
            start=2,
    ):
        worksheet.append([
            requerimento.numero or "",
            requerimento.ano or "",
            requerimento.data,
            requerimento.finalidade or "",
            requerimento.finalidade_outra or "",
            requerimento.nome or "",
            requerimento.nr_cc or "",
            requerimento.data_hora_inicio,
            requerimento.data_hora_fim,
            requerimento.observacoes or "",
        ])

        for coluna in range(
                1,
                len(cabecalhos) + 1,
        ):
            celula = worksheet.cell(
                row=linha_numero,
                column=coluna,
            )
            celula.border = borda
            celula.alignment = Alignment(
                vertical="center",
                wrap_text=True,
            )

            if linha_numero % 2 == 0:
                celula.fill = preenchimento_alternado

        worksheet.cell(
            row=linha_numero,
            column=3,
        ).number_format = "dd/mm/yyyy"

        worksheet.cell(
            row=linha_numero,
            column=8,
        ).number_format = "dd/mm/yyyy hh:mm"

        worksheet.cell(
            row=linha_numero,
            column=9,
        ).number_format = "dd/mm/yyyy hh:mm"

    larguras = {
        1: 10,
        2: 10,
        3: 13,
        4: 38,
        5: 38,
        6: 36,
        7: 20,
        8: 20,
        9: 20,
        10: 45,
    }

    for coluna, largura in larguras.items():
        worksheet.column_dimensions[
            get_column_letter(coluna)
        ].width = largura

    worksheet.freeze_panes = "A2"
    worksheet.auto_filter.ref = worksheet.dimensions
    worksheet.sheet_view.showGridLines = False

    worksheet.page_setup.orientation = "landscape"
    worksheet.page_setup.fitToWidth = 1
    worksheet.page_setup.fitToHeight = 0
    worksheet.sheet_properties.pageSetUpPr.fitToPage = True

    nome_ficheiro = f"requerimentos_autorizacoes_{ano}.xlsx"

    response = HttpResponse(
        content_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )
    )
    response["Content-Disposition"] = (
        f"attachment; filename*=UTF-8''"
        f"{quote(nome_ficheiro)}"
    )

    workbook.save(response)

    return response


CONTROLO_MATERIAL_TEMPLATE_BASE = "gestao/em/sois/controlo_material"


def _cm_ano(request):
    ano_atual = timezone.localdate().year
    valor = request.GET.get("ano") or request.POST.get("ano_filtro") or ano_atual
    try:
        ano = int(valor)
    except (TypeError, ValueError):
        ano = ano_atual
    return max(2000, min(ano, ano_atual + 20))


def _cm_separador(request):
    separador = (
            request.GET.get("separador")
            or request.POST.get("separador")
            or "stock"
    )
    permitidos = {"stock", "requisicoes", "entregas", "global"}
    return separador if separador in permitidos else "stock"


def _cm_pesquisa(request):
    return (request.GET.get("q") or request.POST.get("q") or "").strip()


def _cm_estilizar_form(form, tipo):
    for nome, campo in form.fields.items():
        widget = campo.widget
        classes = widget.attrs.get("class", "").split()

        if getattr(widget, "input_type", "") == "checkbox":
            if "cm-checkbox" not in classes:
                classes.append("cm-checkbox")
        elif "form-control" not in classes:
            classes.append("form-control")

        if nome == "data":
            if "js-cm-datepicker" not in classes:
                classes.append("js-cm-datepicker")
            widget.attrs["autocomplete"] = "off"
            widget.attrs["placeholder"] = "dd/mm/aaaa"

        if nome == "foto":
            widget.attrs["accept"] = "image/*"

        widget.attrs["class"] = " ".join(classes)

    if tipo == "entrega" and "user" in form.fields:
        form.fields["user"].empty_label = "— Entrega externa / preenchimento manual —"

    return form


def _cm_stock_rows(pesquisa=""):
    requisicoes_por_material = (
        SOISRequisicaoMaterial.objects
        .filter(material_id=OuterRef("pk"))
        .order_by()
        .values("material_id")
        .annotate(
            total_requisitado=Sum("quantidade_requisitada"),
            total_recebido=Sum("quantidade_recebida"),
        )
    )
    requisicoes_pendentes_por_material = (
        SOISRequisicaoMaterial.objects
        .filter(material_id=OuterRef("pk"))
        .filter(
            Q(quantidade_recebida__isnull=True)
            | Q(quantidade_recebida=0)
        )
        .order_by()
        .values("material_id")
        .annotate(total_pendente=Sum("quantidade_requisitada"))
    )
    entregas_por_material = (
        SOISEntregaMaterial.objects
        .filter(material_id=OuterRef("pk"))
        .order_by()
        .values("material_id")
        .annotate(total_entregue=Sum("quantidade_entregue"))
    )

    materiais = (
        SOISMaterial.objects
        .annotate(
            total_requisitado=Coalesce(
                Subquery(
                    requisicoes_por_material.values("total_requisitado")[:1],
                    output_field=IntegerField(),
                ),
                0,
            ),
            total_recebido=Coalesce(
                Subquery(
                    requisicoes_por_material.values("total_recebido")[:1],
                    output_field=IntegerField(),
                ),
                0,
            ),
            total_pendente=Coalesce(
                Subquery(
                    requisicoes_pendentes_por_material.values(
                        "total_pendente"
                    )[:1],
                    output_field=IntegerField(),
                ),
                0,
            ),
            total_entregue=Coalesce(
                Subquery(
                    entregas_por_material.values("total_entregue")[:1],
                    output_field=IntegerField(),
                ),
                0,
            ),
        )
        .order_by("material")
    )

    if pesquisa:
        materiais = materiais.filter(
            Q(material__icontains=pesquisa)
            | Q(observacoes__icontains=pesquisa)
        )

    rows = []
    for material in materiais:
        material.stock_atual = max(
            int(material.total_recebido or 0)
            - int(material.total_entregue or 0),
            0,
        )
        material.pendente_receber = int(material.total_pendente or 0)
        rows.append(material)

    return rows


def _cm_requisicoes_queryset(pesquisa="", apenas_pendentes=True):
    queryset = (
        SOISRequisicaoMaterial.objects
        .select_related("material")
        .order_by("-data", "-id")
    )

    if apenas_pendentes:
        queryset = queryset.filter(
            Q(quantidade_recebida__isnull=True)
            | Q(quantidade_recebida=0)
        )

    if pesquisa:
        filtros = (
                Q(material__material__icontains=pesquisa)
                | Q(observacoes__icontains=pesquisa)
        )
        if pesquisa.isdigit():
            filtros |= Q(quantidade_requisitada=int(pesquisa))
            filtros |= Q(quantidade_recebida=int(pesquisa))
        queryset = queryset.filter(filtros)

    return queryset


def _cm_entregas_queryset(ano, pesquisa="", mostrar_todas=False):
    queryset = (
        SOISEntregaMaterial.objects
        .select_related(
            "material",
            "user",
            "user__user",
            "entregue_posto",
        )
        .order_by("-data", "-id")
    )

    if not mostrar_todas:
        queryset = queryset.filter(data__year=ano)

    if pesquisa:
        filtros = (
                Q(material__material__icontains=pesquisa)
                | Q(entregue_nim__icontains=pesquisa)
                | Q(entregue_nome__icontains=pesquisa)
                | Q(entregue_posto__abreviatura__icontains=pesquisa)
                | Q(observacoes__icontains=pesquisa)
                | Q(user__nome__icontains=pesquisa)
                | Q(user__user__username__icontains=pesquisa)
        )
        if pesquisa.isdigit():
            filtros |= Q(quantidade_entregue=int(pesquisa))
        queryset = queryset.filter(filtros)

    return queryset


def _cm_identificacao_entrega(entrega):
    if entrega.user:
        pessoa = entrega.user
        try:
            return pessoa.nim_posto_forma_arma_nome_completo
        except Exception:
            partes = [
                getattr(getattr(pessoa, "user", None), "username", ""),
                getattr(pessoa, "nome", ""),
            ]
            return " ".join(p for p in partes if p).strip()

    partes = [
        entrega.entregue_nim or "",
        getattr(entrega.entregue_posto, "abreviatura", "") if entrega.entregue_posto else "",
        entrega.entregue_nome or "",
    ]
    return " ".join(p for p in partes if p).strip()


def _cm_contexto(request):
    separador = _cm_separador(request)
    pesquisa = _cm_pesquisa(request)
    ano = _cm_ano(request)
    mostrar_todas = str(request.GET.get("todas", "0")) == "1"
    requisicoes_globais = str(request.GET.get("requisicoes_globais", "0")) == "1"

    stock_rows = _cm_stock_rows(pesquisa if separador == "stock" else "")
    requisicoes = _cm_requisicoes_queryset(
        pesquisa if separador in {"requisicoes", "global"} else "",
        apenas_pendentes=(
            False
            if separador == "global"
            else not requisicoes_globais
        ),
    )

    for requisicao in requisicoes:
        requisicao.quantidade_pendente = (
            int(requisicao.quantidade_requisitada or 0)
            if int(requisicao.quantidade_recebida or 0) == 0
            else 0
        )

    entregas = _cm_entregas_queryset(
        ano,
        pesquisa if separador in {"entregas", "global"} else "",
        mostrar_todas=(
            True
            if separador == "global"
            else mostrar_todas
        ),
    )

    total_stock = sum(m.stock_atual for m in stock_rows)
    stock_baixo = sum(1 for m in stock_rows if m.stock_atual <= 0)
    pendentes = _cm_requisicoes_queryset("", apenas_pendentes=True).count()

    return {
        "separador": separador,
        "pesquisa": pesquisa,
        "ano": ano,
        "mostrar_todas": mostrar_todas,
        "requisicoes_globais": requisicoes_globais,
        "stock_rows": stock_rows,
        "requisicoes": requisicoes,
        "entregas": entregas,
        "total_materiais": SOISMaterial.objects.count(),
        "total_stock": total_stock,
        "stock_baixo": stock_baixo,
        "total_pendentes": pendentes,
        "total_entregas_ano": SOISEntregaMaterial.objects.filter(
            data__year=ano
        ).count(),
    }


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_controlo_material(request):
    contexto = _cm_contexto(request)
    ano_atual = timezone.localdate().year
    contexto["anos"] = range(ano_atual + 10, 2020, -1)
    return render(
        request,
        f"{CONTROLO_MATERIAL_TEMPLATE_BASE}/index.html",
        contexto,
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_controlo_material_tabela(request):
    contexto = _cm_contexto(request)

    template = {
        "stock": "_stock.html",
        "requisicoes": "_requisicoes.html",
        "entregas": "_entregas.html",
        "global": "_global.html",
    }[contexto["separador"]]

    html = render_to_string(
        f"{CONTROLO_MATERIAL_TEMPLATE_BASE}/partials/{template}",
        contexto,
        request=request,
    )

    return JsonResponse({
        "success": True,
        "html": html,
        "stats": {
            "materiais": contexto["total_materiais"],
            "stock": contexto["total_stock"],
            "stock_baixo": contexto["stock_baixo"],
            "pendentes": contexto["total_pendentes"],
            "entregas_ano": contexto["total_entregas_ano"],
        },
    })


def _cm_modal_form_response(request, form, tipo, objeto=None):
    html = render_to_string(
        f"{CONTROLO_MATERIAL_TEMPLATE_BASE}/modals/_form_{tipo}.html",
        {
            "form": form,
            "objeto": objeto,
            "ano_filtro": _cm_ano(request),
            "separador": _cm_separador(request),
        },
        request=request,
    )
    return JsonResponse({"success": False, "html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_material_adicionar(request):
    form = _cm_estilizar_form(
        SOISMaterialForm(request.POST or None, request.FILES or None),
        "material",
    )

    if request.method == "POST" and form.is_valid():
        objeto = form.save()
        return JsonResponse({
            "success": True,
            "message": "Material adicionado com sucesso.",
            "id": objeto.pk,
        })

    return _cm_modal_form_response(request, form, "material")


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_material_editar(request, pk=None):
    objeto = get_object_or_404(SOISMaterial, pk=pk)
    form = _cm_estilizar_form(
        SOISMaterialForm(
            request.POST or None,
            request.FILES or None,
            instance=objeto,
        ),
        "material",
    )

    if request.method == "POST" and form.is_valid():
        form.save()
        return JsonResponse({
            "success": True,
            "message": "Material atualizado com sucesso.",
        })

    return _cm_modal_form_response(request, form, "material", objeto)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_material_apagar(request, pk=None):
    objeto = get_object_or_404(SOISMaterial, pk=pk)

    if request.method == "POST":
        nome = objeto.material or "Material"
        objeto.delete()
        return JsonResponse({
            "success": True,
            "message": f"{nome} apagado com sucesso.",
        })

    html = render_to_string(
        f"{CONTROLO_MATERIAL_TEMPLATE_BASE}/modals/_apagar.html",
        {"objeto": objeto, "tipo": "material"},
        request=request,
    )
    return JsonResponse({"success": True, "html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_requisicoes_adicionar(request):
    form = _cm_estilizar_form(
        SOISRequisicaoMaterialForm(request.POST or None),
        "requisicao",
    )

    if request.method == "POST" and form.is_valid():
        objeto = form.save()
        return JsonResponse({
            "success": True,
            "message": "Requisição adicionada com sucesso.",
            "id": objeto.pk,
        })

    return _cm_modal_form_response(request, form, "requisicao")


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_requisicoes_editar(request, pk=None):
    objeto = get_object_or_404(SOISRequisicaoMaterial, pk=pk)
    form = _cm_estilizar_form(
        SOISRequisicaoMaterialForm(request.POST or None, instance=objeto),
        "requisicao",
    )

    if request.method == "POST" and form.is_valid():
        form.save()
        return JsonResponse({
            "success": True,
            "message": "Requisição atualizada com sucesso.",
        })

    return _cm_modal_form_response(request, form, "requisicao", objeto)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_requisicoes_apagar(request, pk=None):
    objeto = get_object_or_404(SOISRequisicaoMaterial, pk=pk)

    if request.method == "POST":
        objeto.delete()
        return JsonResponse({
            "success": True,
            "message": "Requisição apagada com sucesso.",
        })

    html = render_to_string(
        f"{CONTROLO_MATERIAL_TEMPLATE_BASE}/modals/_apagar.html",
        {"objeto": objeto, "tipo": "requisicao"},
        request=request,
    )
    return JsonResponse({"success": True, "html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_controlo_material_entregas(request):
    query = urlencode({"separador": "entregas", "ano": _cm_ano(request)})
    return redirect(f"{reverse('em_sois_controlo_material')}?{query}")


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_controlo_material_entregas_adicionar(request):
    initial = {"data": timezone.localdate()}
    form = _cm_estilizar_form(
        SOISEntregaMaterialForm(request.POST or None, initial=initial),
        "entrega",
    )

    if request.method == "POST" and form.is_valid():
        objeto = form.save()
        return JsonResponse({
            "success": True,
            "message": "Entrega adicionada com sucesso.",
            "id": objeto.pk,
        })

    return _cm_modal_form_response(request, form, "entrega")


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_controlo_material_entregas_editar(request, pk=None):
    objeto = get_object_or_404(SOISEntregaMaterial, pk=pk)
    form = _cm_estilizar_form(
        SOISEntregaMaterialForm(request.POST or None, instance=objeto),
        "entrega",
    )

    if request.method == "POST" and form.is_valid():
        form.save()
        return JsonResponse({
            "success": True,
            "message": "Entrega atualizada com sucesso.",
        })

    return _cm_modal_form_response(request, form, "entrega", objeto)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_controlo_material_entregas_apagar(request, pk=None):
    objeto = get_object_or_404(SOISEntregaMaterial, pk=pk)

    if request.method == "POST":
        objeto.delete()
        return JsonResponse({
            "success": True,
            "message": "Entrega apagada com sucesso.",
        })

    html = render_to_string(
        f"{CONTROLO_MATERIAL_TEMPLATE_BASE}/modals/_apagar.html",
        {"objeto": objeto, "tipo": "entrega"},
        request=request,
    )
    return JsonResponse({"success": True, "html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_material_requisicoes_global(request):
    query = urlencode({
        "separador": "requisicoes",
        "requisicoes_globais": "1",
    })
    return redirect(f"{reverse('em_sois_controlo_material')}?{query}")


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_controlo_material_global(request):
    query = urlencode({"separador": "global"})
    return redirect(f"{reverse('em_sois_controlo_material')}?{query}")


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url="/acesso_negado/")
def em_sois_controlo_material_exportar_excel(request):
    separador = _cm_separador(request)
    contexto = _cm_contexto(request)

    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = {
        "stock": "Stock",
        "requisicoes": "Requisições",
        "entregas": "Entregas",
        "global": "Movimentos",
    }[separador]

    if separador == "stock":
        cabecalhos = [
            "Material", "Requisitado", "Recebido",
            "Pendente", "Entregue", "Stock", "Observações",
        ]
        linhas = [
            [
                m.material or "",
                m.total_requisitado or 0,
                m.total_recebido or 0,
                m.pendente_receber,
                m.total_entregue or 0,
                m.stock_atual,
                m.observacoes or "",
            ]
            for m in contexto["stock_rows"]
        ]
    elif separador == "requisicoes":
        cabecalhos = [
            "Material", "Requisitado", "Recebido",
            "Pendente", "Data", "Observações",
        ]
        linhas = [
            [
                r.material.material if r.material else "",
                r.quantidade_requisitada or 0,
                r.quantidade_recebida or 0,
                r.quantidade_pendente,
                r.data,
                r.observacoes or "",
            ]
            for r in contexto["requisicoes"]
        ]
    elif separador == "entregas":
        cabecalhos = [
            "Material", "Quantidade", "Data",
            "Entregue a", "Observações",
        ]
        linhas = [
            [
                e.material.material if e.material else "",
                e.quantidade_entregue or 0,
                e.data,
                _cm_identificacao_entrega(e),
                e.observacoes or "",
            ]
            for e in contexto["entregas"]
        ]
    else:
        cabecalhos = [
            "Tipo", "Material", "Quantidade requisitada",
            "Quantidade recebida", "Quantidade entregue",
            "Data", "Entregue a", "Observações",
        ]
        movimentos = []
        for r in contexto["requisicoes"]:
            movimentos.append((
                r.data or datetime.date.min,
                ["Requisição", r.material.material if r.material else "",
                 r.quantidade_requisitada or 0, r.quantidade_recebida or 0,
                 "", r.data, "", r.observacoes or ""],
            ))
        for e in contexto["entregas"]:
            movimentos.append((
                e.data or datetime.date.min,
                ["Entrega", e.material.material if e.material else "",
                 "", "", e.quantidade_entregue or 0, e.data,
                 _cm_identificacao_entrega(e), e.observacoes or ""],
            ))
        movimentos.sort(key=lambda item: item[0], reverse=True)
        linhas = [item[1] for item in movimentos]

    worksheet.append(cabecalhos)
    header_fill = PatternFill("solid", fgColor="2F4050")
    header_font = Font(color="FFFFFF", bold=True)
    border_side = Side(style="thin", color="D7DDE2")
    border = Border(
        left=border_side, right=border_side,
        top=border_side, bottom=border_side,
    )

    for cell in worksheet[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.border = border
        cell.alignment = Alignment(
            horizontal="center",
            vertical="center",
            wrap_text=True,
        )

    for row in linhas:
        worksheet.append(row)

    for row in worksheet.iter_rows(min_row=2):
        for cell in row:
            cell.border = border
            cell.alignment = Alignment(vertical="center", wrap_text=True)
            if isinstance(cell.value, datetime.date):
                cell.number_format = "dd/mm/yyyy"

    for col in range(1, worksheet.max_column + 1):
        worksheet.column_dimensions[get_column_letter(col)].width = 22

    worksheet.freeze_panes = "A2"
    worksheet.auto_filter.ref = worksheet.dimensions
    worksheet.sheet_view.showGridLines = False

    nome = f"controlo_material_{separador}.xlsx"
    response = HttpResponse(
        content_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )
    )
    response["Content-Disposition"] = (
        f"attachment; filename*=UTF-8''{quote(nome)}"
    )
    workbook.save(response)
    return response


CARTOES_TEMPLATE_BASE = (
    "gestao/em/sois/pedido_cartoes_acesso_magnetico"
)

CARTOES_SEPARADORES = {
    "global",
    "vinculados",
    "nao_vinculados",
    "formacao",
}


def _cartoes_separador(request):
    """
    Obtém o separador atual.

    Separadores válidos:
    - global;
    - vinculados;
    - nao_vinculados;
    - formacao.
    """

    separador = (
            request.GET.get("separador")
            or request.POST.get("separador")
            or "global"
    ).strip()

    if separador not in CARTOES_SEPARADORES:
        separador = "global"

    return separador


def _cartoes_formatar_numero(numero):
    """
    Formata o número do cartão no formato RT000.
    """

    if numero is None:
        return ""

    try:
        numero = int(numero)
    except (TypeError, ValueError):
        return str(numero)

    return f"RT{numero:03d}"


def _cartoes_motivo_texto(pedido):
    """
    Devolve o motivo do pedido já formatado.
    """

    if pedido.frequencia_curso:
        texto = "Frequência de Curso"

        if pedido.frequencia_curso_data_inicio:
            texto += (
                f" — "
                f"{pedido.frequencia_curso_data_inicio:%d/%m/%Y}"
            )

        if pedido.frequencia_curso_data_fim:
            texto += (
                f" a "
                f"{pedido.frequencia_curso_data_fim:%d/%m/%Y}"
            )

        return texto

    if pedido.colocacao_unidade:
        return "Colocação na Unidade"

    if pedido.diligencia:
        texto = "Diligência"

        if pedido.diligencia_data_inicio:
            texto += (
                f" — "
                f"{pedido.diligencia_data_inicio:%d/%m/%Y}"
            )

        if pedido.diligencia_data_fim:
            texto += (
                f" a "
                f"{pedido.diligencia_data_fim:%d/%m/%Y}"
            )

        return texto

    if pedido.outra_situacao:
        if pedido.outra_situacao_descricao:
            return (
                f"Outra situação — "
                f"{pedido.outra_situacao_descricao}"
            )

        return "Outra situação"

    return ""


def _cartoes_pedido_expirado(pedido, hoje=None):
    """
    Indica se terminou o período do curso ou diligência.
    """

    hoje = hoje or timezone.localdate()

    if (
            pedido.frequencia_curso
            and pedido.frequencia_curso_data_fim
            and pedido.frequencia_curso_data_fim < hoje
    ):
        return True

    if (
            pedido.diligencia
            and pedido.diligencia_data_fim
            and pedido.diligencia_data_fim < hoje
    ):
        return True

    return False


def _cartoes_queryset_base():
    """
    Query principal otimizada.

    Todas as relações necessárias à tabela são carregadas
    antecipadamente para evitar uma consulta por pessoa.
    """

    return (
        SOISCartoesMagneticos.objects
        .select_related(
            "user_interno",
            "user_interno__pessoa_vinculada",
            "user_interno__pessoa_vinculada_foto",
            "user_interno__pessoa_vinculada_contactos",
            "user_interno__pessoa_vinculada_identificacao",
            (
                "user_interno__pessoa_vinculada_identificacao"
                "__posto_categoria_civil"
            ),
            (
                "user_interno__pessoa_vinculada_identificacao"
                "__forma_prestacao_servico"
            ),
            "user_interno__pessoa_vinculada_carreira_qualificacao",
            (
                "user_interno__pessoa_vinculada_carreira_qualificacao"
                "__arma_servico"
            ),
            "user_externo",
            "user_externo__posto_categoria_civil",
            "user_externo__pronome_tratamento",
        )
        .order_by(
            "numero",
            "id",
        )
    )


def _cartoes_aplicar_separador(queryset, separador):
    """
    Aplica o separador selecionado.
    """

    if separador == "vinculados":
        return queryset.filter(
            user_interno__isnull=False,
        )

    if separador == "nao_vinculados":
        return queryset.filter(
            user_externo__isnull=False,
        )

    return queryset


def _cartoes_aplicar_pesquisa(queryset, pesquisa):
    """
    Pesquisa no cartão, pessoa, NIM, Cartão ID, SICAVE ID,
    observações e descrição de outra situação.
    """

    pesquisa = (pesquisa or "").strip()

    if not pesquisa:
        return queryset

    filtros = (
            Q(cartao_iden__icontains=pesquisa)
            | Q(sicave_iden__icontains=pesquisa)
            | Q(observacoes__icontains=pesquisa)
            | Q(outra_situacao_descricao__icontains=pesquisa)
            | Q(user_interno__username__icontains=pesquisa)
            | Q(
        user_interno__pessoa_vinculada__nome__icontains=
        pesquisa
    )
            | Q(
        user_interno__pessoa_vinculada__apelido_em_uso__icontains=
        pesquisa
    )
            | Q(user_externo__nim__icontains=pesquisa)
            | Q(user_externo__nome__icontains=pesquisa)
    )

    numero_pesquisa = (
        pesquisa.upper()
        .replace("RT", "")
        .strip()
    )

    if numero_pesquisa.isdigit():
        filtros |= Q(numero=int(numero_pesquisa))

    return queryset.filter(filtros)


def _cartoes_contexto_tabela(request):
    """
    Constrói a tabela completa, sem qualquer paginação.
    """

    separador = _cartoes_separador(request)
    pesquisa = request.GET.get("q", "").strip()
    hoje = timezone.localdate()

    # ========================================================
    # SECÇÃO FORMAÇÃO
    # ========================================================

    if separador == "formacao":
        registos = (
            FormandosPerfil.objects
            .filter(
                cartao_acesso=True,
                ca_devolvido=False,
            )
            .select_related(
                "user",
                "user__pessoa_vinculada",
                "user__pessoa_vinculada_foto",
                "user__pessoa_vinculada_identificacao",
                (
                    "user__pessoa_vinculada_identificacao"
                    "__posto_categoria_civil"
                ),
                (
                    "user__pessoa_vinculada_identificacao"
                    "__forma_prestacao_servico"
                ),
                "user__pessoa_vinculada_carreira_qualificacao",
                (
                    "user__pessoa_vinculada_carreira_qualificacao"
                    "__arma_servico"
                ),
                "user_nao_vinculado",
                "user_nao_vinculado__posto_categoria_civil",
            )
            .order_by(
                (
                    "user__pessoa_vinculada_identificacao"
                    "__codigo_antiguidade_relativa"
                ),
                "numero_cartao",
            )
        )

        if pesquisa:
            registos = registos.filter(
                Q(user__username__icontains=pesquisa)
                | Q(
                    user__pessoa_vinculada__nome__icontains=
                    pesquisa
                )
                | Q(
                    user__pessoa_vinculada__apelido_em_uso__icontains=
                    pesquisa
                )
                | Q(
                    user_nao_vinculado__nim__icontains=
                    pesquisa
                )
                | Q(
                    user_nao_vinculado__nome__icontains=
                    pesquisa
                )
            )

        return {
            "separador": separador,
            "pesquisa": pesquisa,
            "registos": registos,
            "total": registos.count(),
            "hoje": hoje,
            "modo_formacao": True,
        }

    # ========================================================
    # GLOBAL / VINCULADOS / NÃO VINCULADOS
    # ========================================================

    queryset = _cartoes_queryset_base()

    queryset = _cartoes_aplicar_separador(
        queryset,
        separador,
    )

    queryset = _cartoes_aplicar_pesquisa(
        queryset,
        pesquisa,
    )

    registos = list(queryset)

    for pedido in registos:
        pedido.numero_formatado = _cartoes_formatar_numero(
            pedido.numero
        )

        pedido.motivo_texto = _cartoes_motivo_texto(
            pedido
        )

        pedido.expirado = _cartoes_pedido_expirado(
            pedido,
            hoje,
        )

    return {
        "separador": separador,
        "pesquisa": pesquisa,
        "registos": registos,
        "total": len(registos),
        "hoje": hoje,
        "modo_formacao": False,
    }


def _cartoes_estilizar_formulario(form):
    """
    Aplica classes e configurações visuais ao formulário.
    """

    campos_data = {
        "data",
        "frequencia_curso_data_inicio",
        "frequencia_curso_data_fim",
        "diligencia_data_inicio",
        "diligencia_data_fim",
    }

    campos_checkbox = {
        "frequencia_curso",
        "colocacao_unidade",
        "diligencia",
        "outra_situacao",
    }

    for nome, campo in form.fields.items():
        widget = campo.widget

        classes = (
            widget.attrs.get("class", "")
            .split()
        )

        if nome in campos_checkbox:
            if "cartoes-checkbox" not in classes:
                classes.append("cartoes-checkbox")
        else:
            if "form-control" not in classes:
                classes.append("form-control")

        if nome in campos_data:
            if "js-cartao-datepicker" not in classes:
                classes.append("js-cartao-datepicker")

            widget.attrs["autocomplete"] = "off"
            widget.attrs["placeholder"] = "dd/mm/aaaa"

        widget.attrs["class"] = " ".join(classes)

    return form


def _cartoes_identificacao_pessoa(pedido):
    """
    Identificação utilizada no modal de apagar.
    """

    if pedido.user_interno:
        pessoa = getattr(
            pedido.user_interno,
            "pessoa_vinculada",
            None,
        )

        if pessoa:
            return (
                pessoa.nim_posto_forma_arma_nome_completo
            )

        return pedido.user_interno.username

    if pedido.user_externo:
        partes = []

        if pedido.user_externo.nim:
            partes.append(
                str(pedido.user_externo.nim)
            )

        if pedido.user_externo.posto_categoria_civil:
            partes.append(
                str(
                    pedido.user_externo
                    .posto_categoria_civil
                )
            )

        if pedido.user_externo.nome:
            partes.append(
                pedido.user_externo.nome
            )

        return " ".join(partes)

    return ""


@login_required(login_url="/login/")
@user_passes_test(
    admin_em_sois_sarg_ois,
    login_url="/acesso_negado/",
)
def em_sois_controlo_cartoes_acesso_magnetico(request):
    """
    Página principal única dos cartões magnéticos.
    """

    contexto = _cartoes_contexto_tabela(request)

    contexto.update({
        "total_global": (
            SOISCartoesMagneticos.objects.count()
        ),
        "total_vinculados": (
            SOISCartoesMagneticos.objects
            .filter(user_interno__isnull=False)
            .count()
        ),
        "total_nao_vinculados": (
            SOISCartoesMagneticos.objects
            .filter(user_externo__isnull=False)
            .count()
        ),
        "total_formacao": (
            FormandosPerfil.objects
            .filter(
                cartao_acesso=True,
                ca_devolvido=False,
            )
            .count()
        ),
    })

    return render(
        request,
        f"{CARTOES_TEMPLATE_BASE}/index.html",
        contexto,
    )


@login_required(login_url="/login/")
@user_passes_test(
    admin_em_sois_sarg_ois,
    login_url="/acesso_negado/",
)
def em_sois_cartoes_tabela(request):
    """
    Atualização AJAX da tabela completa.
    """

    contexto = _cartoes_contexto_tabela(request)

    if contexto["modo_formacao"]:
        template = "_tabela_formacao.html"
    else:
        template = "_tabela_pedidos.html"

    html = render_to_string(
        (
            f"{CARTOES_TEMPLATE_BASE}/"
            f"partials/{template}"
        ),
        contexto,
        request=request,
    )

    return JsonResponse({
        "success": True,
        "html": html,
        "total": contexto["total"],
        "separador": contexto["separador"],
    })


@login_required(login_url="/login/")
@user_passes_test(
    admin_em_sois_sarg_ois,
    login_url="/acesso_negado/",
)
def em_sois_cartoes_modal_escolher_pessoa(request):
    """
    Abre o modal AJAX para selecionar uma pessoa antes de criar
    um pedido de cartão de acesso magnético.

    A listagem não utiliza paginação.
    """

    tipo = request.GET.get(
        "tipo",
        "vinculado",
    ).strip()

    if tipo not in {
        "vinculado",
        "nao_vinculado",
    }:
        tipo = "vinculado"

    if tipo == "vinculado":
        utilizadores_com_cartao = (
            SOISCartoesMagneticos.objects
            .filter(
                user_interno__isnull=False,
            )
            .values_list(
                "user_interno_id",
                flat=True,
            )
        )

        pessoas = (
            PessoaVinculada.objects
            .filter(
                conta_administrativa=False,
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões",
                user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=[
                    "CCS",
                    "CompGE",
                    "BTm/CCS",
                    "BTm/CTm",
                    "BTm/CTmAp",
                ],
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=[
                    "Ativo",
                    "Adido",
                    "Adido Permanente",
                    "Soldado Recruta",
                ],
            )
            .exclude(
                user_id__in=utilizadores_com_cartao,
            )
            .select_related(
                "user",
                "user__pessoa_vinculada_identificacao",
                "user__pessoa_vinculada_identificacao__situacao_atual",
                "user__pessoa_vinculada_identificacao__posto_categoria_civil",
                "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
                "user__pessoa_vinculada_colocacao",
                "user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao",
                "user__pessoa_vinculada_colocacao__subunidade",
                "user__pessoa_vinculada_carreira_qualificacao",
                "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
            )
            .order_by(
                "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa",
                "user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem",
                "nome",
                "id",
            )
        )

    else:
        pessoas_com_cartao = (
            SOISCartoesMagneticos.objects
            .filter(
                user_externo__isnull=False,
            )
            .values_list(
                "user_externo_id",
                flat=True,
            )
        )

        pessoas = (
            PessoaNaoVinculada.objects
            .exclude(
                id__in=pessoas_com_cartao,
            )
            .select_related(
                "posto_categoria_civil",
                "pronome_tratamento",
            )
            .order_by(
                "nome",
                "id",
            )
        )

    html = render_to_string(
        f"{CARTOES_TEMPLATE_BASE}/modals/_escolher_pessoa.html",
        {
            "tipo": tipo,
            "pessoas": pessoas,
        },
        request=request,
    )

    return JsonResponse({
        "success": True,
        "html": html,
    })


@login_required(login_url="/login/")
@user_passes_test(
    admin_em_sois_sarg_ois,
    login_url="/acesso_negado/",
)
def em_sois_cartoes_modal_formulario(
        request,
        tipo=None,
        pessoa_id=None,
        pk=None,
):
    """
    Adiciona ou edita cartões através de AJAX.
    """

    pedido = None
    pessoa_vinculada = None
    pessoa_nao_vinculada = None

    if pk:
        pedido = get_object_or_404(
            SOISCartoesMagneticos,
            pk=pk,
        )

        if pedido.user_interno:
            tipo = "vinculado"

            pessoa_vinculada = get_object_or_404(
                PessoaVinculada,
                user=pedido.user_interno,
            )

        elif pedido.user_externo:
            tipo = "nao_vinculado"
            pessoa_nao_vinculada = pedido.user_externo

    else:
        if tipo == "vinculado":
            pessoa_vinculada = get_object_or_404(
                PessoaVinculada,
                pk=pessoa_id,
            )

        elif tipo == "nao_vinculado":
            pessoa_nao_vinculada = get_object_or_404(
                PessoaNaoVinculada,
                pk=pessoa_id,
            )

        else:
            return JsonResponse(
                {
                    "success": False,
                    "message": "Tipo de pessoa inválido.",
                },
                status=400,
            )

    if request.method == "POST":
        form = SOISCartoesMagneticosForm(
            request.POST,
            instance=pedido,
        )

        form = _cartoes_estilizar_formulario(
            form
        )

        if form.is_valid():
            try:
                with transaction.atomic():
                    instance = form.save(
                        commit=False
                    )

                    if tipo == "vinculado":
                        instance.user_interno = (
                            pessoa_vinculada.user
                        )
                        instance.user_externo = None

                    else:
                        instance.user_interno = None
                        instance.user_externo = (
                            pessoa_nao_vinculada
                        )

                    instance.full_clean()
                    instance.save()

                return JsonResponse({
                    "success": True,
                    "message": (
                        "Pedido de cartão guardado "
                        "com sucesso."
                    ),
                })

            except Exception as erro:
                form.add_error(
                    None,
                    str(erro),
                )

    else:
        initial = {}

        if tipo == "vinculado":
            initial["user_interno"] = (
                pessoa_vinculada.user_id
            )

        elif tipo == "nao_vinculado":
            initial["user_externo"] = (
                pessoa_nao_vinculada.pk
            )

        form = SOISCartoesMagneticosForm(
            instance=pedido,
            initial=initial,
        )

        form = _cartoes_estilizar_formulario(
            form
        )

    html = render_to_string(
        f"{CARTOES_TEMPLATE_BASE}/modals/_form.html",
        {
            "form": form,
            "pedido": pedido,
            "tipo": tipo,
            "pessoa_vinculada": pessoa_vinculada,
            "pessoa_nao_vinculada": pessoa_nao_vinculada,
            "pessoa_id": (
                pessoa_vinculada.pk
                if pessoa_vinculada
                else pessoa_nao_vinculada.pk
            ),
        },
        request=request,
    )

    return JsonResponse({
        "success": False,
        "html": html,
    })


@login_required(login_url="/login/")
@user_passes_test(
    admin_em_sois_sarg_ois,
    login_url="/acesso_negado/",
)
def em_sois_cartoes_apagar(request, pk):
    """
    Apaga um cartão através de AJAX.
    """

    pedido = get_object_or_404(
        SOISCartoesMagneticos,
        pk=pk,
    )

    if request.method == "POST":
        pedido.delete()

        return JsonResponse({
            "success": True,
            "message": "Pedido apagado com sucesso.",
        })

    pedido.numero_formatado = (
        _cartoes_formatar_numero(
            pedido.numero
        )
    )

    pedido.identificacao = (
        _cartoes_identificacao_pessoa(
            pedido
        )
    )

    html = render_to_string(
        f"{CARTOES_TEMPLATE_BASE}/modals/_apagar.html",
        {
            "pedido": pedido,
        },
        request=request,
    )

    return JsonResponse({
        "success": False,
        "html": html,
    })


@login_required(login_url="/login/")
@user_passes_test(
    admin_em_sois_sarg_ois,
    login_url="/acesso_negado/",
)
def em_sois_cartoes_numeros_modal(request):
    """
    Mostra todos os cartões RT001 a RT999.

    É feita apenas uma consulta para obter todos os números
    atribuídos.
    """

    numeros_atribuidos = set(
        SOISCartoesMagneticos.objects
        .exclude(numero__isnull=True)
        .exclude(numero=0)
        .values_list(
            "numero",
            flat=True,
        )
    )

    html = render_to_string(
        (
            f"{CARTOES_TEMPLATE_BASE}/"
            f"modals/_numeros_atribuidos.html"
        ),
        {
            "numeros": range(1, 1000),
            "numeros_atribuidos": numeros_atribuidos,
        },
        request=request,
    )

    return JsonResponse({
        "success": True,
        "html": html,
    })


@login_required(login_url="/login/")
@user_passes_test(
    admin_em_sois_sarg_ois,
    login_url="/acesso_negado/",
)
def em_sois_cartoes_exportar_excel(request):
    """
    Exporta todos os registos do separador e pesquisa atuais.
    """

    separador = _cartoes_separador(request)
    pesquisa = request.GET.get(
        "q",
        "",
    ).strip()

    workbook = Workbook()
    worksheet = workbook.active

    if separador == "formacao":
        worksheet.title = "Secção Formação"

        registos = (
            FormandosPerfil.objects
            .filter(
                cartao_acesso=True,
                ca_devolvido=False,
            )
            .select_related(
                "user",
                "user__pessoa_vinculada",
                "user_nao_vinculado",
                "user_nao_vinculado__posto_categoria_civil",
            )
            .order_by(
                "numero_cartao",
            )
        )

        if pesquisa:
            registos = registos.filter(
                Q(user__username__icontains=pesquisa)
                | Q(
                    user__pessoa_vinculada__nome__icontains=
                    pesquisa
                )
                | Q(
                    user_nao_vinculado__nim__icontains=
                    pesquisa
                )
                | Q(
                    user_nao_vinculado__nome__icontains=
                    pesquisa
                )
            )

        cabecalhos = [
            "N.º Cartão",
            "NIM",
            "Identificação",
            "Motivo",
        ]

        linhas = []

        for formando in registos:
            numero = (
                formando.numero_cartao
                if formando.numero_cartao is not None
                else ""
            )

            numero_formatado = ""

            if numero != "":
                numero_formatado = (
                    f"F{int(numero):02d}"
                )

            nim = ""
            identificacao = ""

            if formando.user:
                nim = formando.user.username

                pessoa = getattr(
                    formando.user,
                    "pessoa_vinculada",
                    None,
                )

                if pessoa:
                    identificacao = (
                        pessoa
                        .nim_posto_forma_arma_nome_completo
                    )

            elif formando.user_nao_vinculado:
                nim = (
                        formando.user_nao_vinculado.nim
                        or ""
                )

                identificacao = (
                        formando.user_nao_vinculado.nome
                        or ""
                )

            linhas.append([
                numero_formatado,
                nim,
                identificacao,
                "Frequência de Curso",
            ])

    else:
        registos = _cartoes_queryset_base()

        registos = _cartoes_aplicar_separador(
            registos,
            separador,
        )

        registos = _cartoes_aplicar_pesquisa(
            registos,
            pesquisa,
        )

        titulos = {
            "global": "Global",
            "vinculados": "Vinculados",
            "nao_vinculados": "Não Vinculados",
        }

        worksheet.title = titulos.get(
            separador,
            "Cartões",
        )

        cabecalhos = [
            "N.º Cartão",
            "Cartão ID",
            "SICAVE ID",
            "Tipo",
            "NIM",
            "Identificação",
            "Contacto",
            "Data do Pedido",
            "Motivo",
            "Observações",
        ]

        linhas = []

        for pedido in registos:
            tipo_pessoa = ""
            nim = ""
            identificacao = ""
            contacto = ""

            if pedido.user_interno:
                tipo_pessoa = "Vinculado"
                nim = pedido.user_interno.username

                pessoa = getattr(
                    pedido.user_interno,
                    "pessoa_vinculada",
                    None,
                )

                if pessoa:
                    identificacao = (
                        pessoa
                        .nim_posto_forma_arma_nome_completo
                    )

                contactos = getattr(
                    pedido.user_interno,
                    "pessoa_vinculada_contactos",
                    None,
                )

                if contactos:
                    contacto = " / ".join(
                        valor
                        for valor in [
                            contactos.numero_telemovel,
                            contactos.numero_telefone,
                        ]
                        if valor
                    )

            elif pedido.user_externo:
                tipo_pessoa = "Não Vinculado"

                nim = (
                        pedido.user_externo.nim
                        or ""
                )

                identificacao = (
                        pedido.user_externo.nome
                        or ""
                )

                contacto = (
                        getattr(
                            pedido.user_externo,
                            "numero_telemovel",
                            "",
                        )
                        or getattr(
                    pedido.user_externo,
                    "numero_telefone",
                    "",
                )
                        or ""
                )

            linhas.append([
                _cartoes_formatar_numero(
                    pedido.numero
                ),
                pedido.cartao_iden or "",
                pedido.sicave_iden or "",
                tipo_pessoa,
                nim,
                identificacao,
                contacto,
                pedido.data,
                _cartoes_motivo_texto(
                    pedido
                ),
                pedido.observacoes or "",
            ])

    cor_cabecalho = "2F4050"
    cor_texto_cabecalho = "FFFFFF"
    cor_linha_alternada = "F4F7F9"
    cor_borda = "D7DDE2"

    preenchimento_cabecalho = PatternFill(
        fill_type="solid",
        fgColor=cor_cabecalho,
    )

    preenchimento_alternado = PatternFill(
        fill_type="solid",
        fgColor=cor_linha_alternada,
    )

    fonte_cabecalho = Font(
        color=cor_texto_cabecalho,
        bold=True,
        size=10,
    )

    lado_borda = Side(
        style="thin",
        color=cor_borda,
    )

    borda = Border(
        left=lado_borda,
        right=lado_borda,
        top=lado_borda,
        bottom=lado_borda,
    )

    worksheet.append(cabecalhos)

    for numero_coluna, titulo in enumerate(
            cabecalhos,
            start=1,
    ):
        celula = worksheet.cell(
            row=1,
            column=numero_coluna,
        )

        celula.value = titulo
        celula.fill = preenchimento_cabecalho
        celula.font = fonte_cabecalho
        celula.border = borda
        celula.alignment = Alignment(
            horizontal="center",
            vertical="center",
            wrap_text=True,
        )

    worksheet.row_dimensions[1].height = 30

    for numero_linha, linha in enumerate(
            linhas,
            start=2,
    ):
        worksheet.append(linha)

        for numero_coluna in range(
                1,
                len(cabecalhos) + 1,
        ):
            celula = worksheet.cell(
                row=numero_linha,
                column=numero_coluna,
            )

            celula.border = borda
            celula.alignment = Alignment(
                vertical="center",
                wrap_text=True,
            )

            if numero_linha % 2 == 0:
                celula.fill = preenchimento_alternado

        if separador != "formacao":
            worksheet.cell(
                row=numero_linha,
                column=8,
            ).number_format = "dd/mm/yyyy"

    larguras = {
        1: 15,
        2: 18,
        3: 18,
        4: 18,
        5: 14,
        6: 45,
        7: 22,
        8: 17,
        9: 40,
        10: 42,
    }

    for numero_coluna in range(
            1,
            len(cabecalhos) + 1,
    ):
        letra = get_column_letter(
            numero_coluna
        )

        worksheet.column_dimensions[
            letra
        ].width = larguras.get(
            numero_coluna,
            20,
        )

    worksheet.freeze_panes = "A2"
    worksheet.auto_filter.ref = worksheet.dimensions
    worksheet.sheet_view.showGridLines = False

    worksheet.page_setup.orientation = "landscape"
    worksheet.page_setup.fitToWidth = 1
    worksheet.page_setup.fitToHeight = 0

    nome_ficheiro = (
        f"cartoes_acesso_magnetico_"
        f"{separador}.xlsx"
    )

    response = HttpResponse(
        content_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )
    )

    response["Content-Disposition"] = (
        f"attachment; filename*=UTF-8''"
        f"{quote(nome_ficheiro)}"
    )

    workbook.save(response)

    return response


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_pedido_cartoes_acesso_magnetico_vinculado_imprimir(request, pk=None, pkk=None):
    hoje = timezone.now().date()
    vinculado = 1
    pedido = get_object_or_404(SOISCartoesMagneticos, id=pkk, user_interno_id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)

    context = {
        "vinculado": vinculado,
        "pedido": pedido,
        "pessoa_vinculada": pessoa_vinculada,
        "hoje": hoje,
    }

    return render(request, 'gestao/em/sois/pedido_cartoes_acesso_magnetico/pedido_vinculados.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_sarg_ois, login_url='/acesso_negado/')
def em_sois_pedido_cartoes_acesso_magnetico_nao_vinculado_imprimir(request, pk=None, pkk=None):
    hoje = timezone.now().date()
    nao_vinculado = 1
    pedido = get_object_or_404(SOISCartoesMagneticos, id=pkk, user_externo_id=pk)
    pessoa_nao_vinculada = get_object_or_404(PessoaNaoVinculada, id=pk)

    context = {
        "nao_vinculado": nao_vinculado,
        "pedido": pedido,
        "pessoa_nao_vinculada": pessoa_nao_vinculada,
        "hoje": hoje,
    }

    return render(request, 'gestao/em/sois/pedido_cartoes_acesso_magnetico/pedido_nao_vinculados.html', context)


DATAS_RELEVANTES_TEMPLATE_BASE = (
    "gestao/em/sois/datas_relevantes"
)


def _datas_relevantes_ano(request):
    ano_atual = timezone.localdate().year

    valor = (
            request.GET.get("ano")
            or request.POST.get("ano")
            or ano_atual
    )

    try:
        ano = int(valor)
    except (TypeError, ValueError):
        ano = ano_atual

    return max(2000, min(ano, ano_atual + 20))


def _datas_relevantes_mostrar_passados(request):
    valor = (
            request.GET.get("passados")
            or request.POST.get("passados")
            or ""
    )

    return str(valor).strip().lower() in {
        "1",
        "true",
        "sim",
        "yes",
    }


def _datas_relevantes_queryset(
        ano,
        mostrar_passados=False,
        pesquisa="",
):
    hoje = timezone.localdate()

    queryset = DatasRelevantes.objects.filter(
        data__year=ano,
    )

    if not mostrar_passados:
        queryset = queryset.filter(
            data__gte=hoje,
        )

    pesquisa = (pesquisa or "").strip()

    if pesquisa:
        queryset = queryset.filter(
            Q(evento__icontains=pesquisa)
            | Q(descricao__icontains=pesquisa)
        )

    return queryset.order_by("data", "evento", "id")


def _datas_relevantes_contexto_tabela(request):
    ano = _datas_relevantes_ano(request)
    mostrar_passados = (
        _datas_relevantes_mostrar_passados(request)
    )
    pesquisa = request.GET.get("q", "").strip()
    hoje = timezone.localdate()

    eventos = _datas_relevantes_queryset(
        ano=ano,
        mostrar_passados=mostrar_passados,
        pesquisa=pesquisa,
    )

    return {
        "ano": ano,
        "mostrar_passados": mostrar_passados,
        "pesquisa": pesquisa,
        "hoje": hoje,
        "eventos": eventos,
        "total_eventos": eventos.count(),
    }


def _datas_relevantes_converter_data(valor):
    valor = (valor or "").strip()

    if not valor:
        return None

    for formato in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.datetime.strptime(
                valor,
                formato,
            ).date()
        except ValueError:
            continue

    return None


@login_required(login_url="/login/")
@user_passes_test(
    admin_em_sois,
    login_url="/acesso_negado/",
)
def em_sois_datas_relevantes(request):
    contexto = _datas_relevantes_contexto_tabela(
        request
    )

    ano_atual = timezone.localdate().year

    contexto["anos"] = range(
        ano_atual + 10,
        2020,
        -1,
    )

    return render(
        request,
        f"{DATAS_RELEVANTES_TEMPLATE_BASE}/index.html",
        contexto,
    )


@login_required(login_url="/login/")
@user_passes_test(
    admin_em_sois,
    login_url="/acesso_negado/",
)
def em_sois_datas_relevantes_tabela(request):
    contexto = _datas_relevantes_contexto_tabela(
        request
    )

    html = render_to_string(
        (
            f"{DATAS_RELEVANTES_TEMPLATE_BASE}/"
            "partials/_tabela.html"
        ),
        contexto,
        request=request,
    )

    return JsonResponse({
        "success": True,
        "html": html,
        "total": contexto["total_eventos"],
        "ano": contexto["ano"],
        "mostrar_passados": (
            contexto["mostrar_passados"]
        ),
    })


@login_required(login_url="/login/")
@user_passes_test(
    admin_em_sois,
    login_url="/acesso_negado/",
)
def em_sois_datas_relevantes_modal(request):
    id_evento = request.GET.get("id")
    evento = None

    if id_evento:
        evento = get_object_or_404(
            DatasRelevantes,
            pk=id_evento,
        )

    html = render_to_string(
        (
            f"{DATAS_RELEVANTES_TEMPLATE_BASE}/"
            "modals/_form.html"
        ),
        {
            "evento": evento,
            "ano": _datas_relevantes_ano(request),
            "mostrar_passados": (
                _datas_relevantes_mostrar_passados(
                    request
                )
            ),
        },
        request=request,
    )

    return JsonResponse({
        "success": True,
        "html": html,
    })


@login_required(login_url="/login/")
@user_passes_test(
    admin_em_sois,
    login_url="/acesso_negado/",
)
def em_sois_datas_relevantes_gravar(request):
    if request.method != "POST":
        return JsonResponse(
            {
                "success": False,
                "message": "Método inválido.",
            },
            status=405,
        )

    id_evento = request.POST.get("id")
    data_evento = _datas_relevantes_converter_data(
        request.POST.get("data")
    )
    titulo = (
            request.POST.get("evento")
            or ""
    ).strip()
    descricao = (
            request.POST.get("descricao")
            or ""
    ).strip()

    erros = {}

    if not data_evento:
        erros["data"] = (
            "Indica uma data válida."
        )

    if not titulo:
        erros["evento"] = (
            "Indica o nome do evento."
        )

    evento = None

    if id_evento:
        evento = get_object_or_404(
            DatasRelevantes,
            pk=id_evento,
        )

    if erros:
        html = render_to_string(
            (
                f"{DATAS_RELEVANTES_TEMPLATE_BASE}/"
                "modals/_form.html"
            ),
            {
                "evento": evento,
                "ano": _datas_relevantes_ano(
                    request
                ),
                "mostrar_passados": (
                    _datas_relevantes_mostrar_passados(
                        request
                    )
                ),
                "valores": {
                    "data": (
                            request.POST.get("data")
                            or ""
                    ),
                    "evento": titulo,
                    "descricao": descricao,
                },
                "erros": erros,
            },
            request=request,
        )

        return JsonResponse({
            "success": False,
            "html": html,
        })

    if evento is None:
        evento = DatasRelevantes()

    evento.data = data_evento
    evento.evento = titulo
    evento.descricao = descricao
    evento.save()

    return JsonResponse({
        "success": True,
        "message": (
            "Data relevante guardada com sucesso."
        ),
    })


@login_required(login_url="/login/")
@user_passes_test(
    admin_em_sois,
    login_url="/acesso_negado/",
)
def em_sois_datas_relevantes_apagar(
        request,
        pk,
):
    evento = get_object_or_404(
        DatasRelevantes,
        pk=pk,
    )

    if request.method == "POST":
        evento.delete()

        return JsonResponse({
            "success": True,
            "message": (
                "Data relevante apagada com sucesso."
            ),
        })

    html = render_to_string(
        (
            f"{DATAS_RELEVANTES_TEMPLATE_BASE}/"
            "modals/_apagar.html"
        ),
        {
            "evento": evento,
        },
        request=request,
    )

    return JsonResponse({
        "success": True,
        "html": html,
    })


@login_required(login_url="/login/")
@user_passes_test(
    admin_em_sois,
    login_url="/acesso_negado/",
)
def em_sois_datas_relevantes_exportar_excel(
        request,
):
    ano = _datas_relevantes_ano(request)
    mostrar_passados = (
        _datas_relevantes_mostrar_passados(request)
    )
    pesquisa = request.GET.get("q", "").strip()

    eventos = _datas_relevantes_queryset(
        ano=ano,
        mostrar_passados=mostrar_passados,
        pesquisa=pesquisa,
    )

    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = f"Datas Relevantes {ano}"

    cabecalhos = [
        "Data",
        "Evento",
        "Descrição",
        "Estado",
    ]

    preenchimento_cabecalho = PatternFill(
        fill_type="solid",
        fgColor="2F4050",
    )
    preenchimento_alternado = PatternFill(
        fill_type="solid",
        fgColor="F4F7F9",
    )
    fonte_cabecalho = Font(
        color="FFFFFF",
        bold=True,
        size=10,
    )
    lado_borda = Side(
        style="thin",
        color="D7DDE2",
    )
    borda = Border(
        left=lado_borda,
        right=lado_borda,
        top=lado_borda,
        bottom=lado_borda,
    )

    worksheet.append(cabecalhos)

    for coluna, titulo in enumerate(
            cabecalhos,
            start=1,
    ):
        celula = worksheet.cell(
            row=1,
            column=coluna,
        )
        celula.value = titulo
        celula.fill = preenchimento_cabecalho
        celula.font = fonte_cabecalho
        celula.border = borda
        celula.alignment = Alignment(
            horizontal="center",
            vertical="center",
            wrap_text=True,
        )

    hoje = timezone.localdate()

    for linha, evento in enumerate(
            eventos,
            start=2,
    ):
        worksheet.append([
            evento.data,
            evento.evento or "",
            evento.descricao or "",
            (
                "Realizado"
                if evento.data < hoje
                else "Próximo"
            ),
        ])

        for coluna in range(
                1,
                len(cabecalhos) + 1,
        ):
            celula = worksheet.cell(
                row=linha,
                column=coluna,
            )
            celula.border = borda
            celula.alignment = Alignment(
                vertical="center",
                wrap_text=True,
            )

            if linha % 2 == 0:
                celula.fill = preenchimento_alternado

        worksheet.cell(
            row=linha,
            column=1,
        ).number_format = "dd/mm/yyyy"

    larguras = {
        1: 15,
        2: 40,
        3: 65,
        4: 15,
    }

    for coluna, largura in larguras.items():
        worksheet.column_dimensions[
            get_column_letter(coluna)
        ].width = largura

    worksheet.freeze_panes = "A2"
    worksheet.auto_filter.ref = worksheet.dimensions
    worksheet.sheet_view.showGridLines = False

    worksheet.page_setup.orientation = "landscape"
    worksheet.page_setup.fitToWidth = 1
    worksheet.page_setup.fitToHeight = 0
    worksheet.sheet_properties.pageSetUpPr.fitToPage = True

    nome_ficheiro = (
        f"datas_relevantes_{ano}.xlsx"
    )

    response = HttpResponse(
        content_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )
    )
    response["Content-Disposition"] = (
        f"attachment; filename*=UTF-8''"
        f"{quote(nome_ficheiro)}"
    )

    workbook.save(response)

    return response


# SOIS MULTIMÉDIA

def _get_foto_url(foto_field):
    if foto_field:
        try:
            return foto_field.url
        except Exception:
            return None
    return None


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_multimedia, login_url='/acesso_negado/')
def em_sois_multimedia_pessoas_fotos(request):
    pessoas = (
        PessoaVinculada.objects.filter(
            Q(
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
                user__pessoa_vinculada_identificacao__em_formacao=False,
                user__pessoa_vinculada_colocacao__subunidade__isnull=False,
            ),
            conta_administrativa=False,
        )
        .select_related(
            'user',
            'user__pessoa_vinculada_identificacao',
            'user__pessoa_vinculada_identificacao__situacao_atual',
            'user__pessoa_vinculada_identificacao__situacao_geral',
            'user__pessoa_vinculada_identificacao__posto_categoria_civil',
            'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
            'user__pessoa_vinculada_carreira_qualificacao__arma_servico',
            'user__pessoa_vinculada_colocacao__subunidade',
            'user__pessoa_vinculada_foto',
        )
        .distinct()
        .order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
    )

    pessoas_lista = []
    for pessoa in pessoas:
        foto_obj = getattr(pessoa.user, 'pessoa_vinculada_foto', None)

        pessoas_lista.append({
            'id': pessoa.id,
            'pessoa': pessoa,
            'foto_url': _get_foto_url(foto_obj.foto) if foto_obj else None,
            'foto_lateral_url': _get_foto_url(foto_obj.foto_lateral) if foto_obj else None,
            'subunidade_abreviatura_interna': (
                pessoa.user.pessoa_vinculada_colocacao.subunidade.abreviatura_interna
                if getattr(pessoa.user, 'pessoa_vinculada_colocacao', None)
                   and pessoa.user.pessoa_vinculada_colocacao.subunidade
                else ''
            )
        })

    context = {
        'pessoas': pessoas_lista,
    }
    return render(request, 'gestao/em/sois/multimedia/pessoas_fotos/pessoas_fotos.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_multimedia, login_url='/acesso_negado/')
def em_sois_multimedia_pessoas_fotos_modal(request, pessoa_id):
    pessoa = get_object_or_404(
        PessoaVinculada.objects.select_related(
            'user',
            'user__pessoa_vinculada_colocacao__subunidade',
            'user__pessoa_vinculada_identificacao',
            'user__pessoa_vinculada_identificacao__situacao_geral',
            'user__pessoa_vinculada_identificacao__posto_categoria_civil',
            'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
            'user__pessoa_vinculada_carreira_qualificacao__arma_servico',
        ),
        pk=pessoa_id
    )

    foto_obj, _ = PessoaVinculadaFoto.objects.get_or_create(user=pessoa.user)

    form = PessoaVinculadaFotoForm(instance=foto_obj)

    html = render_to_string(
        'gestao/em/sois/multimedia/pessoas_fotos/modal_editar_fotos.html',
        {
            'pessoa': pessoa,
            'foto_obj': foto_obj,
            'form': form,
        },
        request=request
    )

    return JsonResponse({'html': html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_sois_multimedia, login_url='/acesso_negado/')
def em_sois_multimedia_pessoas_fotos_guardar(request, pessoa_id):
    if request.method != 'POST':
        return JsonResponse({'success': False, 'erro': 'Método inválido.'}, status=405)

    pessoa = get_object_or_404(PessoaVinculada, pk=pessoa_id)
    foto_obj, _ = PessoaVinculadaFoto.objects.get_or_create(user=pessoa.user)

    form = PessoaVinculadaFotoForm(request.POST, request.FILES, instance=foto_obj)

    if form.is_valid():
        form.save()

        foto_url = _get_foto_url(foto_obj.foto)
        foto_lateral_url = _get_foto_url(foto_obj.foto_lateral)

        return JsonResponse({
            'success': True,
            'message': 'Fotos atualizadas com sucesso.',
            'foto_url': foto_url,
            'foto_lateral_url': foto_lateral_url,
        })

    html = render_to_string(
        'gestao/em/sois/multimedia/pessoas_fotos/modal_editar_fotos.html',
        {
            'pessoa': pessoa,
            'foto_obj': foto_obj,
            'form': form,
        },
        request=request
    )

    return JsonResponse({
        'success': False,
        'html': html,
    }, status=400)
